"""Underground auxiliary-fan VoD concept model.

This is an energy-accounting and scenario-screening model, NOT a ventilation
network solver or safety control system. All default values are illustrative.
Replace them with mine-approved measurements and engineering data before use.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Iterable
import json
import math

from fan_performance import FanCurve

HOURS = 24
POWER_FACTOR = 0.88  # Illustrative only; replace with measured/billed site value.

# Illustrative efficiency curve only. Values represent combined fan/motor/drive
# efficiency for the simplified electrical-input affinity-law calculation.
# Replace with manufacturer test data for the actual fan/VFD installation.
DEFAULT_EFFICIENCY_CURVE = [
    (0.40, 0.45),
    (0.45, 0.50),
    (0.60, 0.62),
    (0.75, 0.75),
    (1.00, 0.86),
]

@dataclass
class Fan:
    name: str
    rated_electrical_kw: float = 75.0
    low_flow_ratio: float = 0.45
    minimum_required_flow_ratio: float = 0.45
    low_start_hour: int = 0
    low_end_hour: int = 6  # end is exclusive
    efficiency_curve: list[tuple[float, float]] = field(
        default_factory=lambda: list(DEFAULT_EFFICIENCY_CURVE)
    )
    # Optional hourly demand floor, as a fraction of rated/design airflow.
    # Defaults to 0.0 (no additional demand floor) unless explicitly supplied.
    demand_profile: list[float] = field(default_factory=lambda: [0.0] * HOURS)
    enabled: bool = True
    # Optional measured fan curve and quadratic system resistance. When both
    # are supplied, measured operating-point power replaces the simplified
    # affinity-law/efficiency estimate for this fan.
    fan_curve: FanCurve | None = None
    system_resistance_pa_s2_per_m6: float | None = None

    def validate(self) -> None:
        if not self.name.strip():
            raise ValueError("Fan name cannot be blank")
        if (self.fan_curve is None) != (self.system_resistance_pa_s2_per_m6 is None):
            raise ValueError(
                f"{self.name}: provide both fan_curve and system_resistance_pa_s2_per_m6, or neither"
            )
        if self.system_resistance_pa_s2_per_m6 is not None and (
            not math.isfinite(self.system_resistance_pa_s2_per_m6)
            or self.system_resistance_pa_s2_per_m6 <= 0
        ):
            raise ValueError(f"{self.name}: system resistance coefficient K must be positive and finite")
        if not math.isfinite(self.rated_electrical_kw) or self.rated_electrical_kw <= 0:
            raise ValueError(f"{self.name}: rated electrical kW must be positive")
        for label, value in (("low_flow_ratio", self.low_flow_ratio),
                             ("minimum_required_flow_ratio", self.minimum_required_flow_ratio)):
            if not 0 < value <= 1:
                raise ValueError(f"{self.name}: {label} must be in (0, 1]")
        if not (0 <= self.low_start_hour < 24 and 0 < self.low_end_hour <= 24):
            raise ValueError(f"{self.name}: schedule hours must be within 0..24")
        if self.low_end_hour <= self.low_start_hour:
            raise ValueError(f"{self.name}: low-flow end must be after start")
        if len(self.demand_profile) != HOURS:
            raise ValueError(f"{self.name}: demand_profile must contain 24 values")
        if any(not 0 <= x <= 1 for x in self.demand_profile):
            raise ValueError(f"{self.name}: demand profile values must be in [0, 1]")
        if self.fan_curve is None:
            if len(self.efficiency_curve) < 2:
                raise ValueError(f"{self.name}: efficiency curve needs at least two points")
            points = sorted(self.efficiency_curve)
            if points[0][0] > self.minimum_required_flow_ratio or points[-1][0] < 1:
                raise ValueError(f"{self.name}: efficiency curve must cover the configured minimum flow through 100% flow")
            if any(not (0 < q <= 1 and 0 < eta <= 1) for q, eta in points):
                raise ValueError(f"{self.name}: curve flow and efficiency values must be in (0, 1]")
            if any(points[i][0] >= points[i+1][0] for i in range(len(points)-1)):
                raise ValueError(f"{self.name}: efficiency curve flow points must be unique")

    def efficiency_at(self, flow_ratio: float) -> float:
        points = sorted(self.efficiency_curve)
        if flow_ratio <= points[0][0]:
            return points[0][1]
        for (q0, e0), (q1, e1) in zip(points, points[1:]):
            if q0 <= flow_ratio <= q1:
                fraction = (flow_ratio - q0) / (q1 - q0)
                return e0 + fraction * (e1 - e0)
        return points[-1][1]

    def baseline_operating_point(self) -> dict[str, float] | None:
        """Return the measured full-speed operating point, if configured."""
        if self.fan_curve is None:
            return None
        return self.fan_curve.operating_point(
            system_resistance_pa_s2_per_m6=self.system_resistance_pa_s2_per_m6
        )

    def baseline_electrical_power_kw(self) -> float:
        """Full-flow electrical input from measurements, or the legacy rating."""
        point = self.baseline_operating_point()
        return point["electrical_input_kw"] if point is not None else self.rated_electrical_kw

    def electrical_power_kw(self, flow_ratio: float) -> float:
        """Electrical input at a requested fraction of full-speed airflow.

        With measured data, affinity scaling is applied to the fan curve and
        the resulting operating point is solved against the same quadratic
        system resistance. Without measured data, the original simplified
        estimate is retained for backward compatibility.
        """
        if not 0 < flow_ratio <= 1:
            raise ValueError("Flow ratio must be in (0, 1]")
        if self.fan_curve is not None:
            point = self.fan_curve.operating_point(
                system_resistance_pa_s2_per_m6=self.system_resistance_pa_s2_per_m6,
                speed_ratio=flow_ratio,
            )
            return point["electrical_input_kw"]
        eta_full = self.efficiency_at(1.0)
        eta_part = self.efficiency_at(flow_ratio)
        return self.rated_electrical_kw * flow_ratio**3 * eta_full / eta_part

    def scheduled_flow(self, hour: int, forced_full_flow_hours: set[int]) -> float:
        if not 0 <= hour < HOURS:
            raise ValueError("Hour must be between 0 and 23")
        if not self.enabled:
            return 0.0
        if hour in forced_full_flow_hours:
            return 1.0
        in_window = self.low_start_hour <= hour < self.low_end_hour
        requested = self.low_flow_ratio if in_window else 1.0
        # A schedule can never request below either the configured engineering
        # floor or the hourly demand floor. Those floors must be set by site staff.
        return min(1.0, max(requested, self.minimum_required_flow_ratio,
                             self.demand_profile[hour]))

@dataclass
class Tariff:
    peak_bwp_per_kwh: float = 2.24
    standard_bwp_per_kwh: float = 1.60
    off_peak_bwp_per_kwh: float = 1.15
    peak_hours: tuple[int, ...] = (7, 8, 9, 18, 19, 20)
    off_peak_hours: tuple[int, ...] = (0, 1, 2, 3, 4, 5, 22, 23)
    demand_bwp_per_kva_month: float = 0.0  # zero until confirmed from bill/tariff

    def validate(self) -> None:
        values = (self.peak_bwp_per_kwh, self.standard_bwp_per_kwh,
                  self.off_peak_bwp_per_kwh, self.demand_bwp_per_kva_month)
        if any(not math.isfinite(x) or x < 0 for x in values):
            raise ValueError("Tariff values must be finite and non-negative")
        if any(h < 0 or h > 23 for h in self.peak_hours + self.off_peak_hours):
            raise ValueError("Tariff hours must be between 0 and 23")
        if set(self.peak_hours) & set(self.off_peak_hours):
            raise ValueError("Peak and off-peak tariff hour sets must not overlap")

    def rate(self, hour: int) -> float:
        if hour in self.peak_hours:
            return self.peak_bwp_per_kwh
        if hour in self.off_peak_hours:
            return self.off_peak_bwp_per_kwh
        return self.standard_bwp_per_kwh

@dataclass
class Finance:
    capex_bwp: float = 850_000.0
    annual_maintenance_bwp: float = 45_000.0
    discount_rate: float = 0.12
    project_life_years: int = 5
    operating_days_per_year: int = 365
    annual_tariff_escalation: float = 0.0

    def validate(self) -> None:
        if not math.isfinite(self.capex_bwp) or not math.isfinite(self.annual_maintenance_bwp):
            raise ValueError("CAPEX and maintenance must be finite")
        if self.capex_bwp < 0 or self.annual_maintenance_bwp < 0:
            raise ValueError("CAPEX and maintenance must be non-negative")
        if not 0 <= self.discount_rate < 1:
            raise ValueError("Discount rate must be in [0, 1)")
        if self.project_life_years < 1 or not 0 <= self.operating_days_per_year <= 366:
            raise ValueError("Project life must be positive and operating days 0..366")
        if not math.isfinite(self.annual_tariff_escalation) or self.annual_tariff_escalation <= -1:
            raise ValueError("Tariff escalation must be finite and greater than -100%")

def default_fans() -> list[Fan]:
    return [Fan(name=f"F{i}") for i in range(1, 7)]

def evaluate(fans: Iterable[Fan] | None = None, tariff: Tariff | None = None,
             finance: Finance | None = None,
             forced_full_flow_hours: Iterable[int] = ()) -> dict:
    fans = list(fans if fans is not None else default_fans())
    tariff = tariff or Tariff()
    finance = finance or Finance()
    forced = set(forced_full_flow_hours)
    if any(not isinstance(h, int) or h < 0 or h > 23 for h in forced):
        raise ValueError("Forced full-flow hours must be integers between 0 and 23")
    tariff.validate()
    finance.validate()
    for fan in fans:
        fan.validate()
    if not fans:
        raise ValueError("At least one fan is required")
    if len({fan.name for fan in fans}) != len(fans):
        raise ValueError("Fan names must be unique")

    baseline_points = {
        f.name: f.baseline_operating_point()
        for f in fans if f.enabled and f.fan_curve is not None
    }
    baseline_power = {
        f.name: (baseline_points[f.name]["electrical_input_kw"]
                 if f.name in baseline_points else
                 (f.rated_electrical_kw if f.enabled else 0.0))
        for f in fans
    }
    baseline_kw, scheduled_kw, baseline_kwh, scheduled_kwh = [], [], 0.0, 0.0
    hourly_base_cost, hourly_scheduled_cost, hourly_flow = [], [], {f.name: [] for f in fans}
    hourly_fan_power = {f.name: [] for f in fans}
    for hour in range(HOURS):
        base = sum(baseline_power[f.name] for f in fans if f.enabled)
        scheduled = 0.0
        for fan in fans:
            flow = fan.scheduled_flow(hour, forced)
            hourly_flow[fan.name].append(flow)
            fan_kw = fan.electrical_power_kw(flow) if fan.enabled else 0.0
            hourly_fan_power[fan.name].append(fan_kw)
            if fan.enabled:
                scheduled += fan_kw
        baseline_kw.append(base)
        scheduled_kw.append(scheduled)
        baseline_kwh += base
        scheduled_kwh += scheduled
        rate = tariff.rate(hour)
        hourly_base_cost.append(base * rate)
        hourly_scheduled_cost.append(scheduled * rate)

    base_energy_cost = sum(hourly_base_cost)
    scheduled_energy_cost = sum(hourly_scheduled_cost)
    daily_energy_saving = base_energy_cost - scheduled_energy_cost
    base_peak_kva = max(baseline_kw, default=0.0) / POWER_FACTOR
    scheduled_peak_kva = max(scheduled_kw, default=0.0) / POWER_FACTOR
    monthly_demand_saving = max(0.0, base_peak_kva - scheduled_peak_kva) * tariff.demand_bwp_per_kva_month
    annual_energy_saving = daily_energy_saving * finance.operating_days_per_year
    annual_net_cashflow = annual_energy_saving + monthly_demand_saving * 12 - finance.annual_maintenance_bwp
    cashflows = []
    npv = -finance.capex_bwp
    for year in range(1, finance.project_life_years + 1):
        energy_component = annual_energy_saving * (1 + finance.annual_tariff_escalation) ** (year - 1)
        net = energy_component + monthly_demand_saving * 12 - finance.annual_maintenance_bwp
        cashflows.append(net)
        npv += net / (1 + finance.discount_rate) ** year
    payback_months = (finance.capex_bwp / annual_net_cashflow * 12
                      if annual_net_cashflow > 0 else math.inf)
    energy_reduction = 1 - scheduled_kwh / baseline_kwh if baseline_kwh else 0.0
    return {
        "baseline_kw": baseline_kw, "scheduled_kw": scheduled_kw,
        "baseline_kwh_day": baseline_kwh, "scheduled_kwh_day": scheduled_kwh,
        "baseline_energy_cost_bwp_day": base_energy_cost,
        "scheduled_energy_cost_bwp_day": scheduled_energy_cost,
        "daily_energy_saving_bwp": daily_energy_saving,
        "monthly_energy_saving_bwp_30_5d": daily_energy_saving * 30.5,
        "energy_reduction_fraction": energy_reduction,
        "baseline_peak_kva": base_peak_kva,
        "scheduled_peak_kva": scheduled_peak_kva,
        "monthly_demand_saving_bwp": monthly_demand_saving,
        "annual_net_cashflow_bwp_year1": annual_net_cashflow,
        "annual_cashflows_bwp": cashflows,
        "simple_payback_months": payback_months,
        "npv_bwp": npv,
        "hourly_baseline_cost_bwp": hourly_base_cost,
        "hourly_scheduled_cost_bwp": hourly_scheduled_cost,
        "hourly_flow_ratio": hourly_flow,
        "hourly_fan_electrical_kw": hourly_fan_power,
        "fan_baseline_electrical_kw": baseline_power,
        "fan_baseline_operating_points": baseline_points,
        "fan_power_method": {
            f.name: ("measured_fan_curve" if f.fan_curve is not None
                     else "illustrative_efficiency_curve") for f in fans
        },
        "forced_full_flow_hours": sorted(forced),
        "warnings": [
            "Illustrative concept model; not validated with site data.",
            "Flow floors, demand profiles and forced full-flow hours require mine approval.",
            "The affinity-law/efficiency-curve method is simplified; verify against actual fan, motor and VFD curves.",
            "No ventilation-network pressure/quantity solver, gas dispersion model or safety certification is included.",
        ],
    }

def sensitivity_analysis() -> list[dict]:
    """Illustrative one-variable-at-a-time scenarios; not probabilistic risk analysis."""
    scenarios = []
    for capex in (850_000.0, 1_500_000.0, 2_500_000.0):
        r = evaluate(finance=Finance(capex_bwp=capex))
        scenarios.append({"scenario": f"CAPEX BWP {capex:,.0f}",
                          "payback_months": r["simple_payback_months"], "npv_bwp": r["npv_bwp"]})
    for flow in (0.45, 0.60, 0.75):
        fans = default_fans()
        for fan in fans:
            fan.low_flow_ratio = flow
            fan.minimum_required_flow_ratio = min(fan.minimum_required_flow_ratio, flow)
        r = evaluate(fans=fans)
        scenarios.append({"scenario": f"Requested low flow {flow:.0%}",
                          "payback_months": r["simple_payback_months"], "npv_bwp": r["npv_bwp"]})
    return scenarios

def result_summary(result: dict) -> str:
    pay = result["simple_payback_months"]
    pay_text = f"{pay:.1f} months" if math.isfinite(pay) else "Not achieved"
    return "\n".join([
        f"Baseline energy cost : BWP {result['baseline_energy_cost_bwp_day']:,.2f}/day",
        f"Scheduled energy cost: BWP {result['scheduled_energy_cost_bwp_day']:,.2f}/day",
        f"Daily energy saving  : BWP {result['daily_energy_saving_bwp']:,.2f}/day",
        f"Energy reduction     : {result['energy_reduction_fraction']:.1%}",
        f"Peak demand          : {result['baseline_peak_kva']:.1f} to {result['scheduled_peak_kva']:.1f} kVA",
        f"Demand saving        : BWP {result['monthly_demand_saving_bwp']:,.2f}/month",
        f"Simple payback       : {pay_text}",
        f"NPV                  : BWP {result['npv_bwp']:,.2f}",
    ])

if __name__ == "__main__":
    r = evaluate(forced_full_flow_hours=())
    print(result_summary(r))
    print("\nOne-variable sensitivity (illustrative):")
    for row in sensitivity_analysis():
        pay = row["payback_months"]
        pay_text = f"{pay:.1f} months" if math.isfinite(pay) else "Not achieved"
        print(f"  {row['scenario']:<30} payback={pay_text:>14}  NPV=BWP {row['npv_bwp']:,.2f}")
    with open("model_results.json", "w", encoding="utf-8") as f:
        json.dump(r, f, indent=2)
