# Underground Mine Auxiliary Ventilation on Demand (VoD) — Version 2.0

**A student computational concept model for screening the potential energy impact of scheduled auxiliary-fan operation.** It is not a mine ventilation design, operational control system, safety case, or investment-grade feasibility study.

**Author:** Pako Aaron  
**Programme:** BEng (Hons) Mechanical and Energy Engineering candidate  
**Institution:** Botswana International University of Science and Technology (BIUST), Botswana

> **Safety boundary:** Never use this simulator to set actual mine airflow, authorise fan shutdown, clear a blast, determine re-entry, or override mine procedures. All ventilation requirements and safety responses must be determined and approved by the mine's competent ventilation and safety personnel. No site data have been supplied or used.

## Purpose

This project explores whether scheduling auxiliary fans during periods of lower ventilation demand could reduce electrical energy consumption while respecting user-entered minimum airflow floors and full-flow override hours. It is intended as a discussion and learning tool for a supervised industrial attachment, where actual fan data, ventilation surveys, operating schedules and tariff information could be reviewed under mine supervision.

## Version 2.0 features

- Six separately configurable example fans rather than one aggregated fan input.
- Per-fan requested low-flow ratio, low-flow time window and minimum airflow floor.
- Optional hourly demand profile in the Python model.
- Piecewise-linear fan/motor/drive efficiency curve used with a simplified affinity-law electrical-power relationship.
- Explicit full-flow override hours for hypothetical emergency and blast-clearance scenarios. These are manually entered scenario flags, not sensor logic or a blast/re-entry model.
- Time-of-use energy costing, configurable financial assumptions, demand-charge calculation, simple payback and discounted NPV.
- Input validation, boundary tests and an interactive browser simulator.
- Measured fan-curve operating-point solver (`fan_performance.py`) can now be attached to individual Python-model fans. The hourly model solves each requested speed against that fan’s quadratic system resistance and uses the resulting electrical input in energy, tariff and finance calculations. Fans without measured curves retain the original illustrative method.

## Model method

For each enabled fan and hour, the model selects a requested flow ratio. Outside its low-flow window the request is 100%. During the window it is the fan's configured low-flow request. The model then applies the larger of the requested flow, the minimum required flow floor and the hourly demand floor. A manually specified full-flow override hour takes precedence over all schedule reductions.

The simplified electrical input relationship is:

\[
P_{e,2}=P_{e,1}\left(\frac{Q_2}{Q_1}\right)^3\frac{\eta_1}{\eta_2}
\]

This affinity-law relationship is an approximation; it does not solve the fan operating point against a system resistance curve. Actual fan, motor and VFD curves, duct resistance, leakage, pressure, density and operating limits must be reviewed before applying the method to a mine.

Hourly energy cost is calculated as aggregate electrical input in kW multiplied by the hourly tariff in BWP/kWh for one hour. Baseline operation holds each enabled fan at rated electrical input for all 24 hours. Scheduled operation uses the per-fan schedule and floors.

Peak-demand savings are calculated only when scheduled aggregate peak kVA is below baseline peak kVA. The example uses a power factor of 0.88, an explicit placeholder; replace it with measured/billed site information. The demand-charge rate defaults to zero because the applicable tariff and billing basis have not been verified.

Annual energy savings are scaled by user-entered operating days. Annual maintenance is deducted from annual cash flow. NPV discounts annual cash flows over the selected project life. Tariff escalation can be set by the user. Simple payback is a screening metric and does not account for ramp-up, tax, financing, depreciation, replacement costs or installation downtime.

## Default assumptions — not verified facts

| Input | Illustrative default | Evidence required before site use |
|---|---:|---|
| Fan population | 6 fans | Fan register and operating scope |
| Rated electrical input | 75 kW per fan | Nameplate plus measured electrical input |
| Low-flow request | 45% | Approved ventilation demand and fan operating limits |
| Minimum airflow floor | 45% | Heading-by-heading ventilation requirement and approval |
| Low-flow window | 00:00–06:00 | Shift roster, equipment use and ventilation plan |
| Efficiency curve | 40%:45%; 45%:50%; 60%:62%; 75%:75%; 100%:86% | Manufacturer test data / measured fan and drive performance |
| Power factor | 0.88 | Metered or billed site value |
| TOU energy rates | 2.24 / 1.60 / 1.15 BWP/kWh | Applicable electricity bill and tariff schedule |
| Demand charge | BWP 0/kVA/month | Actual tariff; defaults to zero until verified |
| Capital cost | BWP 850,000 | Supplier quotations and installation scope |
| Annual maintenance | BWP 45,000 | Maintenance history / supplier estimate |
| Discount rate / life | 12% / 5 years | Project owner-approved financial assumptions |
| Operating days | 365 | Actual operating calendar / availability |

The efficiency curve is deliberately visible in `vod_model.py` and must not be mistaken for a manufacturer curve. The HTML simulator uses the same illustrative points. If the curve is changed in Python, update the `EFF` array in `index.html` as well.

## Illustrative default run

With the six example 75 kW fans, the 45% request from 00:00–06:00, the illustrative efficiency curve and the default time-of-use rates, the Python model returns:

| Measure | Model output |
|---|---:|
| Baseline daily energy cost | BWP 17,388.00 |
| Scheduled daily energy cost | BWP 14,769.66 |
| Daily energy-cost saving | BWP 2,618.34 |
| Energy reduction | 21.1% |
| Peak demand reduction | 0 kVA |
| Demand-charge saving | BWP 0.00/month |
| Year-1 net cash flow | BWP 910,693.31 |
| Simple payback | 11.2 months |
| 5-year NPV at 12% | BWP 2,432,845.56 |

These figures are reproduced by the included Python model. They are not forecasts or verified mine savings. They are sensitive to the illustrative fan power, efficiency curve, tariff, operating schedule and financial inputs.

## Measured fan-curve integration

The separate `fan_performance.py` module uses measured or manufacturer fan-curve points recorded at one common reference speed. Each point contains airflow (m³/s), static pressure (Pa) and electrical input (kW). It estimates wire-to-air efficiency from \(\eta=Q\Delta p/(1000P_e)\), interpolates the measured fan curve, and solves the intersection with a quadratic system curve \(\Delta p=KQ^2\) by bisection. Fan affinity scaling is available for speed ratios up to 1.0.

The existing `SITE_DATA_TEMPLATE.csv` includes the required fields. To load a fan's measured points:

```python
from fan_performance import load_fan_curve_csv

curve = load_fan_curve_csv("SITE_DATA_TEMPLATE.csv", fan_id="AUX-01")
point = curve.operating_point(system_resistance_pa_s2_per_m6=4.2, speed_ratio=0.95)
print(point)
```

The example resistance value is illustrative, not a Botswana mine value. With airflow in m³/s, K has units Pa·s²/m⁶. All selected points must be complete and recorded at one common fan speed. The loader rejects mixed-speed data rather than silently combining incompatible measurements.

**Integration status:** the Python hourly model now accepts an optional `fan_curve` and `system_resistance_pa_s2_per_m6` for each `Fan`. When supplied together, the full-speed measured operating point defines baseline electrical input. During a scheduled hour, the requested flow ratio is applied as a fan speed ratio under the affinity-law assumption; the solver recomputes the fan/system intersection and electrical input. That electrical input feeds the hourly load, tariff, demand and financial calculations. If no measured curve is attached, the original illustrative efficiency-curve method remains active. The integration is still a single-fan/quadratic-system approximation for each fan, not a branched mine network solver, and it does not establish safe airflow.

Example integration in `vod_model.py`:

```python
from fan_performance import load_fan_curve_csv
from vod_model import Fan, evaluate

measured_curve = load_fan_curve_csv("SITE_DATA_TEMPLATE.csv", fan_id="AUX-01")
fan = Fan(
    name="AUX-01",
    low_flow_ratio=0.70,
    minimum_required_flow_ratio=0.70,
    fan_curve=measured_curve,
    system_resistance_pa_s2_per_m6=4.2,  # illustrative only; derive from site data
)
results = evaluate(fans=[fan])
print(results["fan_baseline_operating_points"]["AUX-01"])
print(results["hourly_fan_electrical_kw"]["AUX-01"])
```

The flow ratio is interpreted relative to the fan's full-speed operating point on the supplied system curve. The speed-ratio mapping depends on the fan affinity laws and an unchanged quadratic system resistance. It must not be treated as a measured VFD control calibration. If a requested point falls outside the measured fan curve, the model raises an error instead of silently extrapolating.

## Safety and engineering limitations

The model does **not** include:
- a three-dimensional ventilation solver, or network interactions within the hourly scenario model (the separate `ventilation_network.py` solver is not yet connected to it);
- fan pressure-flow operating-point calculations or duct leakage;
- gas concentration, gas dispersion, dust or diesel particulate calculations;
- blast timing, blast clearance criteria, re-entry certification or contaminant clearance time;
- real gas sensors, sensor failure modes, communications, interlocks or safety integrity levels;
- worker/equipment tracking or live heading occupancy;
- thermal loads, refrigeration, primary ventilation or interactions with other fans;
- actual mine regulations, site standards or approved ventilation plans.

The full-flow override is a simple scenario switch only. It does not establish what a safe response should be. A real system would require site-defined cause-and-effect logic, competent engineering review, fail-safe behaviour, testing, management of change and formal approval.

## Files

- `vod_model.py` — Python model and command-line summary.
- `fan_performance.py` — supplementary measured fan-curve/system-resistance operating-point calculation and CSV loader.
- `ventilation_network.py` — separate steady-state multi-branch network solver; see `NETWORK_SOLVER_METHOD.md`.
- `tests/test_ventilation_network.py` — analytical and input-validation tests for the network solver.
- `tests/test_fan_performance.py` — tests for the supplementary operating-point solver and CSV loader.
- `index.html` — self-contained interactive browser simulator.
- `tests/test_vod_model.py` — automated boundary and logic tests.
- `TECHNICAL_METHOD.md` — methodology and site-data validation plan.
- `requirements.txt` — core model uses the Python standard library only.
- `SITE_DATA_TEMPLATE.csv` — starter structure for supervised site-data collection.

## Run and test

Python 3.10 or later is recommended.

```bash
python vod_model.py
python -m unittest discover -s tests -v
```

Open `index.html` directly in a modern browser to use the simulator. No server or external JavaScript package is required.

## Site data required for a supervised pilot assessment

1. Fan register: make/model, duty, motor rating, VFD details, installation location and maintenance status.
2. Manufacturer fan curves and motor/VFD efficiency data.
3. Measured fan electrical power/current, speed, pressure and airflow at representative operating points.
4. Ventilation survey by heading, including quantity, pressure, leakage and duct condition.
5. Shift roster, worker location/occupancy and diesel equipment schedule.
6. Blasting schedule, approved clearance/re-entry procedure and ventilation officer-defined override requirements.
7. Gas, dust and diesel particulate monitoring data and site action limits.
8. Electricity bills, tariff schedule, power factor and demand-billing method.
9. Supplier quotations, installation scope, downtime, maintenance and commissioning costs.
10. Site engineering, safety and management-of-change approvals.

A suitable first data-collection exercise would be a supervised baseline survey and review of existing logs. The mine should determine the appropriate monitoring period and scope.
