"""Measured fan-curve operating-point calculations for the VoD research prototype.

This module is a single-fan engineering calculation, not a mine-wide network
solver and not a safety or control system. Input points must be measured or
manufacturer-supplied at one common reference speed. The calculated operating
point must be reviewed by a competent ventilation engineer.
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class FanCurve:
    """Fan curve points at one reference speed.

    Each point is (airflow_m3_s, static_pressure_pa, electrical_input_kw).
    Electrical input is used to estimate wire-to-air efficiency at each point.
    """

    points: tuple[tuple[float, float, float], ...]
    reference_speed_rpm: float

    def __post_init__(self) -> None:
        if not math.isfinite(self.reference_speed_rpm) or self.reference_speed_rpm <= 0:
            raise ValueError("Reference fan speed must be positive and finite")
        if len(self.points) < 2:
            raise ValueError("At least two measured fan-curve points are required")
        ordered = tuple(sorted(self.points, key=lambda p: p[0]))
        if ordered != self.points:
            raise ValueError("Fan-curve points must be ordered by increasing airflow")
        for q, pressure, electrical_kw in self.points:
            if not all(math.isfinite(v) for v in (q, pressure, electrical_kw)):
                raise ValueError("Fan-curve values must be finite")
            if q <= 0 or pressure <= 0 or electrical_kw <= 0:
                raise ValueError("Airflow, static pressure and electrical input must be positive")
            eta = q * pressure / (1000.0 * electrical_kw)
            if not 0 < eta <= 1:
                raise ValueError(
                    "Calculated wire-to-air efficiency must be in (0, 1]; "
                    "check units and measurements"
                )
        if any(self.points[i][0] >= self.points[i + 1][0]
               for i in range(len(self.points) - 1)):
            raise ValueError("Airflow values must be unique and increasing")
        if any(self.points[i][1] <= self.points[i + 1][1]
               for i in range(len(self.points) - 1)):
            raise ValueError("Static pressure must decrease as airflow increases")

    @property
    def maximum_airflow_m3_s(self) -> float:
        return self.points[-1][0]

    def _efficiency_at_normalized_flow(self, flow_ratio: float) -> float:
        ratios = [p[0] / self.maximum_airflow_m3_s for p in self.points]
        efficiencies = [p[0] * p[1] / (1000.0 * p[2]) for p in self.points]
        if flow_ratio < ratios[0] or flow_ratio > ratios[-1]:
            raise ValueError("Operating point is outside measured efficiency data")
        for i in range(len(ratios) - 1):
            lo, hi = ratios[i], ratios[i + 1]
            if lo <= flow_ratio <= hi:
                fraction = (flow_ratio - lo) / (hi - lo)
                return efficiencies[i] + fraction * (efficiencies[i + 1] - efficiencies[i])
        return efficiencies[-1]

    def operating_point(
        self,
        system_resistance_pa_s2_per_m6: float,
        speed_ratio: float = 1.0,
        iterations: int = 100,
    ) -> dict[str, float]:
        """Solve fan pressure = K*Q² by bisection on the measured curve.

        Fan affinity scaling is applied to the reference curve:
        Q scales with speed ratio and pressure with speed ratio squared.
        Speed ratios above 1.0 are deliberately rejected because overspeed
        operation requires separate manufacturer and site approval.
        """
        k = system_resistance_pa_s2_per_m6
        if not math.isfinite(k) or k <= 0:
            raise ValueError("System resistance coefficient K must be positive and finite")
        if not math.isfinite(speed_ratio) or not 0 < speed_ratio <= 1:
            raise ValueError("Speed ratio must be in (0, 1]")
        if not isinstance(iterations, int) or iterations < 1:
            raise ValueError("Bisection iterations must be a positive integer")

        speed = speed_ratio
        scaled = [
            (q * speed, pressure * speed**2)
            for q, pressure, _ in self.points
        ]

        # The difference is fan pressure minus system pressure. A valid
        # intersection must be bracketed by the measured curve endpoints.
        def residual(q: float, p: float) -> float:
            return p - k * q**2

        low_q, low_p = scaled[0]
        high_q, high_p = scaled[-1]
        low_value = residual(low_q, low_p)
        high_value = residual(high_q, high_p)
        if low_value < 0 or high_value > 0:
            raise ValueError(
                "No operating-point intersection is bracketed by the measured "
                "fan curve; obtain a wider curve or review system resistance"
            )

        # Find the adjacent measured segment containing the sign change.
        bracket = None
        for (q0, p0), (q1, p1) in zip(scaled, scaled[1:]):
            if residual(q0, p0) >= 0 and residual(q1, p1) <= 0:
                bracket = (q0, p0, q1, p1)
                break
        if bracket is None:
            raise ValueError("Could not bracket a unique operating point")

        q0, p0, q1, p1 = bracket
        lo, hi = q0, q1
        for _ in range(iterations):
            mid = (lo + hi) / 2.0
            fraction = (mid - q0) / (q1 - q0)
            fan_pressure = p0 + fraction * (p1 - p0)
            if residual(mid, fan_pressure) > 0:
                lo = mid
            else:
                hi = mid

        airflow = (lo + hi) / 2.0
        fraction = (airflow - q0) / (q1 - q0)
        fan_pressure = p0 + fraction * (p1 - p0)
        normalized_flow = airflow / (self.maximum_airflow_m3_s * speed)
        efficiency = self._efficiency_at_normalized_flow(normalized_flow)
        electrical_kw = airflow * fan_pressure / (1000.0 * efficiency)
        system_pressure = k * airflow**2
        return {
            "airflow_m3_s": airflow,
            "fan_static_pressure_pa": fan_pressure,
            "system_pressure_pa": system_pressure,
            "wire_to_air_efficiency": efficiency,
            "electrical_input_kw": electrical_kw,
            "speed_ratio": speed,
            "reference_speed_rpm": self.reference_speed_rpm,
        }


def load_fan_curve_csv(
    path: str | Path,
    fan_id: str,
    speed_tolerance_rpm: float = 1.0,
) -> FanCurve:
    """Load measured points for one fan from SITE_DATA_TEMPLATE-compatible CSV.

    Required columns: fan_id, airflow_m3_s, static_pressure_pa,
    measured_electrical_kw, fan_speed_rpm. Selected points must all be recorded
    at the same reference speed (within speed_tolerance_rpm).
    """
    if not fan_id.strip():
        raise ValueError("fan_id cannot be blank")
    if not math.isfinite(speed_tolerance_rpm) or speed_tolerance_rpm < 0:
        raise ValueError("Speed tolerance must be finite and non-negative")

    required = {
        "fan_id", "airflow_m3_s", "static_pressure_pa",
        "measured_electrical_kw", "fan_speed_rpm",
    }
    rows: list[tuple[float, float, float, float]] = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")
        for row in reader:
            if (row.get("fan_id") or "").strip() != fan_id:
                continue
            values = (
                float(row["airflow_m3_s"]),
                float(row["static_pressure_pa"]),
                float(row["measured_electrical_kw"]),
                float(row["fan_speed_rpm"]),
            )
            rows.append(values)

    if len(rows) < 2:
        raise ValueError(f"At least two complete measured points are required for fan {fan_id}")
    speeds = [row[3] for row in rows]
    reference_speed = sum(speeds) / len(speeds)
    if max(abs(speed - reference_speed) for speed in speeds) > speed_tolerance_rpm:
        raise ValueError(
            "Selected fan points were recorded at different speeds; "
            "group or normalize measurements to one reference speed first"
        )

    points = tuple(sorted(
        ((q, pressure, electrical_kw) for q, pressure, electrical_kw, _ in rows),
        key=lambda point: point[0],
    ))
    return FanCurve(points=points, reference_speed_rpm=reference_speed)
