# Technical Method and Site-Validation Plan

## Objective

Screen the energy and financial implications of user-defined schedules for underground auxiliary fans. The model is a conceptual comparison between continuous rated operation and a scheduled scenario. It does not calculate required mine airflow or establish safe operating conditions.

## Calculation sequence

1. Define each fan's rated electrical input, efficiency curve, low-flow request, minimum required flow and schedule.
2. For each hour, identify whether the fan is in its scheduled low-flow window.
3. Apply the hourly demand floor and minimum airflow floor. A manually entered forced-full-flow hour overrides the reduced-flow request.
4. Estimate electrical input using the cubic affinity-law relationship with interpolated efficiency correction.
5. Sum individual fan loads to obtain aggregate hourly load.
6. Apply the configured time-of-use tariff to each hourly load to estimate daily energy cost.
7. Compare baseline and scheduled daily energy, energy cost and aggregate peak kVA.
8. Calculate annualised cash flow, simple payback and discounted NPV using user-entered financial assumptions.

## Core equations

\[
P_{e,2}=P_{e,1}\left(Q_2/Q_1\right)^3(\eta_1/\eta_2)
\]

\[
E_{day}=\sum_{h=0}^{23}P_h\Delta t,\quad \Delta t=1\;hour
\]

\[
C_{day}=\sum_{h=0}^{23}P_h T_h\Delta t
\]

\[
S_{annual}=S_{daily}D_{operating}+S_{demand,monthly}(12)-M_{annual}
\]

\[
NPV=-CAPEX+\sum_{y=1}^{N}\frac{CF_y}{(1+r)^y}
\]

The demand-charge calculation uses the difference between baseline and scheduled aggregate peak kVA, multiplied by the entered monthly demand-charge rate. It returns zero if the schedule does not reduce peak demand.

## Measured fan-curve integration into the hourly model

A `Fan` can optionally be configured with both a `FanCurve` and `system_resistance_pa_s2_per_m6`. The model first solves the full-speed fan/system intersection to establish baseline electrical input. For a scheduled airflow fraction `q_r` relative to that full-speed operating point, it applies `speed_ratio = q_r`, using the affinity-law relationship that airflow scales with speed for an unchanged quadratic system resistance. The fan curve is then re-solved at that speed; calculated electrical input is recorded for that fan and hour and passed into aggregate hourly load, tariff costing, peak-demand calculation, annual cash flow, payback and NPV.

If measured-curve inputs are absent, the legacy rated-kW and illustrative efficiency-curve method is retained. The result includes `fan_power_method`, `fan_baseline_operating_points`, `fan_baseline_electrical_kw` and `hourly_fan_electrical_kw` to make the source of each fan power value auditable. No extrapolation is performed: if a measured curve does not bracket the required operating point, the run fails with a `ValueError`.

This is a per-fan quadratic system approximation. It assumes the supplied resistance coefficient remains valid over the schedule and does not model network interactions, duct leakage changes, parallel fans or pressure coupling between branches. The affinity-law mapping is a modelling assumption, not an approved VFD command or ventilation-control strategy.

## Validation plan

The automated tests check that:

- 100% flow returns rated electrical input;
- a 100% flow request produces no energy saving;
- the minimum airflow floor cannot be breached by the schedule;
- the hourly demand floor is respected;
- forced-full-flow hours override reduced-flow requests;
- invalid schedules are rejected;
- unchanged peak demand produces no demand-charge saving;
- NPV behaves correctly in a zero-operating-savings case.

These are software logic tests, not physical validation. A physical validation exercise requires measured fan power, airflow and pressure at multiple operating points, comparison with manufacturer data, and review by the mine ventilation engineer.

## Recommended supervised site workflow

**Gate 1 — data and scope:** agree on the fans/headings, obtain approved ventilation requirements and collect fan, VFD, duct, shift, equipment, blast, gas and electricity data.

**Gate 2 — baseline model:** reproduce measured baseline airflow and electrical input within tolerances agreed with the mine. Investigate discrepancies rather than calibrating blindly.

**Gate 3 — candidate scenarios:** only evaluate schedules that meet the approved minimum airflow and operational demand requirements. Test abnormal events and override assumptions with the ventilation officer.

**Gate 4 — independent review:** have a competent mine ventilation engineer and electrical/controls personnel review assumptions, calculations, failure modes and management-of-change requirements.

**Gate 5 — pilot decision:** the mine alone decides whether a controlled pilot is justified. The student model must not be connected to operational controls or used to command fans.


## Supplementary measured fan-curve operating-point module

The separate `fan_performance.py` module adds a more physical single-fan calculation. It accepts measured or manufacturer-supplied operating points recorded at one common reference speed. Each point contains airflow (m³/s), static pressure (Pa) and electrical input (kW).

For each measured point, wire-to-air efficiency is estimated as:

\[
\eta_{wire-air}=\frac{Q\,\Delta p}{1000\,P_e}
\]

where electrical input (P_e) is in kW. The module linearly interpolates the measured fan pressure curve and solves its intersection with the assumed system curve:

\[
\Delta p_{system}=KQ^2
\]

The operating point is found by bisection on a bracketed measured-curve segment. A speed ratio can be applied using the fan affinity scaling (Q\propto N) and (\Delta p\propto N^2). Overspeed ratios above the reference speed are rejected.

Example:

```python
from fan_performance import FanCurve

curve = FanCurve(
    points=(
        (12.0, 1800.0, 32.0),
        (16.0, 1500.0, 42.0),
        (20.0, 1050.0, 48.0),
    ),
    reference_speed_rpm=1480.0,
)

point = curve.operating_point(
    system_resistance_pa_s2_per_m6=4.2,
    speed_ratio=0.95,
)
print(point)
```

The numbers above are illustrative only. The system-resistance coefficient K has units Pa·s²/m⁶ when airflow is in m³/s. It must be derived from a site measurement or engineering model with consistent units. The measured fan points must cover the expected operating point and be recorded at a common speed. The CSV loader can read the existing site template using `fan_id`, `airflow_m3_s`, `static_pressure_pa`, `measured_electrical_kw` and `fan_speed_rpm`.

The 24-hour scheduling and finance calculation can use this module for each fan that has a measured curve. Each fan is still modelled against its own quadratic system curve. It does not model a branched mine network, parallel fan interactions, leakage, transient behaviour or statutory airflow requirements. The mine's competent ventilation engineer must determine the system curve and approve the interpretation of all measurements.

### Measurement quality requirements

- Use calibrated instruments and record calibration status.
- Record airflow, static pressure, electrical input and fan speed at each operating point.
- Keep the fan configuration, damper position, duct arrangement and measurement location documented.
- Use points at a common reference speed, or normalize them under a separately reviewed engineering method before importing.
- Do not extrapolate beyond the measured curve range.
- Investigate physically implausible efficiencies, inconsistent units and non-monotonic data before modelling.
- Retain the raw measurements and metadata; do not replace them with smoothed or inferred values without documenting the transformation.

The software checks basic numerical consistency. It does not certify instrument accuracy or measurement validity.
