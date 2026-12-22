"""Configurable electricity-bill calculator for Botswana VoD scenarios.

This module calculates bill components from explicit tariff inputs. It does not
contain official BPC rates and does not infer unverified tariff rules.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import math
from typing import Iterable


def _non_negative_finite(name: str, value: float) -> None:
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be a finite, non-negative number.")


@dataclass(frozen=True)
class TimeBand:
    """A daily local-clock time band; end_hour is exclusive."""

    name: str
    start_hour: int
    end_hour: int
    rate_per_kwh: float

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Time-band name cannot be empty.")
        if not (0 <= self.start_hour < self.end_hour <= 24):
            raise ValueError("Time band must satisfy 0 <= start_hour < end_hour <= 24.")
        _non_negative_finite("Time-band energy rate", self.rate_per_kwh)


@dataclass(frozen=True)
class Levy:
    """A documented variable levy applied per kWh or as a fraction of energy charge."""

    name: str
    basis: str
    rate: float

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Levy name cannot be empty.")
        if self.basis not in {"per_kwh", "percentage_of_energy_charge"}:
            raise ValueError("Levy basis must be 'per_kwh' or 'percentage_of_energy_charge'.")
        _non_negative_finite("Levy rate", self.rate)


@dataclass(frozen=True)
class TariffConfig:
    """Customer tariff configuration; rates are supplied by the user, not hardcoded."""

    name: str
    flat_energy_rate_per_kwh: float | None = None
    demand_rate_per_kva: float = 0.0
    fixed_charge_per_period: float = 0.0
    time_bands: tuple[TimeBand, ...] = ()
    levies: tuple[Levy, ...] = ()
    currency: str = "BWP"

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Tariff name cannot be empty.")
        if self.currency != "BWP":
            raise ValueError("This Botswana tariff engine currently supports BWP only.")
        if self.flat_energy_rate_per_kwh is not None:
            _non_negative_finite("Flat energy rate", self.flat_energy_rate_per_kwh)
        _non_negative_finite("Demand rate", self.demand_rate_per_kva)
        _non_negative_finite("Fixed charge", self.fixed_charge_per_period)
        if bool(self.time_bands) == (self.flat_energy_rate_per_kwh is not None):
            raise ValueError("Specify exactly one of a flat energy rate or time bands.")
        if self.time_bands:
            ordered = sorted(self.time_bands, key=lambda band: band.start_hour)
            if ordered[0].start_hour != 0 or ordered[-1].end_hour != 24:
                raise ValueError("Time bands must cover the complete local day from hour 0 to hour 24.")
            for previous, current in zip(ordered, ordered[1:]):
                if current.start_hour < previous.end_hour:
                    raise ValueError("Time bands must not overlap.")
                if current.start_hour > previous.end_hour:
                    raise ValueError("Time bands must cover every local hour without gaps.")
        if len({levy.name for levy in self.levies}) != len(self.levies):
            raise ValueError("Levy names must be unique.")


@dataclass(frozen=True)
class LoadInterval:
    """One billing-meter interval; energy is kWh for the interval."""

    timestamp: datetime
    energy_kwh: float
    apparent_power_kva: float | None = None
    active_power_kw: float | None = None
    power_factor: float | None = None

    def __post_init__(self) -> None:
        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise ValueError("Load-interval timestamps must include a timezone.")
        _non_negative_finite("Interval energy", self.energy_kwh)
        if self.apparent_power_kva is not None:
            _non_negative_finite("Apparent power", self.apparent_power_kva)
        if self.active_power_kw is not None:
            _non_negative_finite("Active power", self.active_power_kw)
        if self.power_factor is not None:
            if not math.isfinite(self.power_factor) or not (0 < self.power_factor <= 1):
                raise ValueError("Power factor must be greater than 0 and no more than 1.")
        if self.active_power_kw is not None and self.power_factor is not None:
            if self.apparent_power_kva is not None:
                raise ValueError("Provide measured kVA or kW plus power factor, not both.")
        elif self.active_power_kw is not None and self.power_factor is None:
            if self.apparent_power_kva is None:
                raise ValueError("Active power requires power factor to estimate kVA.")


@dataclass(frozen=True)
class BillResult:
    currency: str
    energy_kwh: float
    energy_charge: float
    demand_kva: float
    demand_charge: float
    fixed_charge: float
    levy_total: float
    total: float
    energy_by_band_kwh: dict[str, float]


@dataclass(frozen=True)
class ScenarioComparison:
    baseline: BillResult
    vod: BillResult
    bill_saving: float
    energy_saving_kwh: float
    demand_reduction_kva: float


def _interval_kva(interval: LoadInterval) -> float:
    if interval.apparent_power_kva is not None:
        return interval.apparent_power_kva
    if interval.active_power_kw is not None and interval.power_factor is not None:
        return interval.active_power_kw / interval.power_factor
    raise ValueError(
        "A demand charge requires measured kVA or interval kW and power factor "
        "for every load interval."
    )


def _validate_interval_sequence(records: tuple[LoadInterval, ...]) -> None:
    """Reject duplicate or out-of-order meter timestamps.

    Gaps are allowed because missing-data policy is customer-specific, but
    callers must inspect coverage before treating a result as a complete bill.
    """
    timestamps = [record.timestamp for record in records]
    if len(set(timestamps)) != len(timestamps):
        raise ValueError("Load intervals must not contain duplicate timestamps.")
    if timestamps != sorted(timestamps):
        raise ValueError("Load intervals must be supplied in chronological order.")


def calculate_bill(
    intervals: Iterable[LoadInterval],
    tariff: TariffConfig,
    *,
    billed_demand_kva_override: float | None = None,
) -> BillResult:
    """Calculate a billing-period estimate from interval energy and demand data.

    The demand value is the maximum supplied interval-average kVA unless a
    verified billed-demand value is explicitly supplied. Each kVA (or kW/PF)
    record must represent the tariff's actual demand averaging interval, not
    an instantaneous reading or arbitrary snapshot. No six-month
    ratchet/lookback is inferred; supplied intervals must represent the
    applicable billing period. Missing intervals are not imputed.
    """
    records = tuple(intervals)
    if not records:
        raise ValueError("At least one load interval is required.")
    _validate_interval_sequence(records)

    energy_by_band: dict[str, float] = {}
    energy_charge = 0.0
    total_energy = 0.0

    for interval in records:
        total_energy += interval.energy_kwh
        if tariff.time_bands:
            hour = interval.timestamp.hour
            matches = [
                band for band in tariff.time_bands
                if band.start_hour <= hour < band.end_hour
            ]
            if len(matches) != 1:
                raise ValueError(
                    f"No unique time band covers local hour {hour:02d}:00."
                )
            band = matches[0]
            energy_by_band[band.name] = (
                energy_by_band.get(band.name, 0.0) + interval.energy_kwh
            )
            energy_charge += interval.energy_kwh * band.rate_per_kwh
        else:
            energy_by_band["flat"] = energy_by_band.get("flat", 0.0) + interval.energy_kwh
            energy_charge += interval.energy_kwh * float(tariff.flat_energy_rate_per_kwh)

    if tariff.demand_rate_per_kva > 0:
        if billed_demand_kva_override is None:
            demand_kva = max(_interval_kva(record) for record in records)
        else:
            _non_negative_finite("Billed demand override", billed_demand_kva_override)
            demand_kva = billed_demand_kva_override
    else:
        if billed_demand_kva_override is not None:
            raise ValueError("A billed-demand override was supplied but no demand charge applies.")
        demand_kva = 0.0

    demand_charge = demand_kva * tariff.demand_rate_per_kva
    levy_total = 0.0
    for levy in tariff.levies:
        if levy.basis == "per_kwh":
            levy_total += total_energy * levy.rate
        else:
            levy_total += energy_charge * levy.rate

    fixed_charge = tariff.fixed_charge_per_period
    total = energy_charge + demand_charge + fixed_charge + levy_total
    return BillResult(
        currency=tariff.currency,
        energy_kwh=total_energy,
        energy_charge=energy_charge,
        demand_kva=demand_kva,
        demand_charge=demand_charge,
        fixed_charge=fixed_charge,
        levy_total=levy_total,
        total=total,
        energy_by_band_kwh=energy_by_band,
    )


def compare_scenarios(
    baseline_intervals: Iterable[LoadInterval],
    vod_intervals: Iterable[LoadInterval],
    tariff: TariffConfig,
) -> ScenarioComparison:
    """Compare two aligned whole-site profiles under the same tariff.

    Use whole-site intervals for demand-charge attribution. Fan-only peaks are
    not equivalent to the mine's billed maximum demand.
    """
    baseline_records = tuple(baseline_intervals)
    vod_records = tuple(vod_intervals)
    if not baseline_records or not vod_records:
        raise ValueError("Baseline and VoD profiles must both contain load intervals.")
    _validate_interval_sequence(baseline_records)
    _validate_interval_sequence(vod_records)
    if len(baseline_records) != len(vod_records):
        raise ValueError("Baseline and VoD profiles must contain the same number of intervals.")
    if [x.timestamp for x in baseline_records] != [x.timestamp for x in vod_records]:
        raise ValueError("Baseline and VoD profiles must have matching timestamps.")

    baseline = calculate_bill(baseline_records, tariff)
    vod = calculate_bill(vod_records, tariff)
    return ScenarioComparison(
        baseline=baseline,
        vod=vod,
        bill_saving=baseline.total - vod.total,
        energy_saving_kwh=baseline.energy_kwh - vod.energy_kwh,
        demand_reduction_kva=baseline.demand_kva - vod.demand_kva,
    )
