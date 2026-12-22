# Underground Mine Ventilation-on-Demand (VoD)
## Engineering decision-support and techno-economic simulation framework

**Status: Research prototype — Version 2.0**

This repository contains a Python-based concept model for screening the potential energy and cost implications of scheduled underground auxiliary-fan operation. It combines a simplified fan-power relationship, configurable operating schedules, time-of-use energy costing and basic project-finance calculations.

The project is being developed as an engineering decision-support and research tool. The current implementation includes a separate steady-state network solver that has been checked by unit tests only. It is **not** a field-validated mine-ventilation model, autonomous VoD controller, safety system, or investment-grade feasibility study.

**Author:** Pako Aaron  
**Programme:** BEng (Hons) Mechanical and Energy Engineering candidate  
**Institution:** Botswana International University of Science and Technology (BIUST), Botswana

> **Critical safety boundary:** Do not use this software to determine required mine airflow, reduce or stop an operating fan, clear a blast, authorise personnel re-entry, or override mine procedures. Ventilation requirements and operational decisions must be established and approved by the mine's competent ventilation and safety personnel. This prototype must not be connected to operational fan controls.

---

## 1. The engineering problem

Underground mine ventilation can be a significant electricity consumer, but its share of total mine electricity varies substantially with mine depth, layout, production method, climate, refrigeration demand, fan configuration and operating conditions. This project therefore does not assume a universal ventilation-energy percentage.

The specific opportunity explored here is whether **scheduled operation of selected auxiliary fans** could reduce electrical energy use during periods when ventilation demand is lower, while respecting minimum airflow inputs and full-flow override periods defined by the user.

The model does not decide when airflow is safe to reduce. Any proposed operating schedule or minimum airflow must come from an approved ventilation plan and a site-specific assessment.

---

## 2. What is implemented

The current Version 2.0 Python model includes:

- Six separately configurable example fans.
- Per-fan rated electrical input, requested low-flow ratio and minimum required airflow floor.
- Configurable low-flow time windows and optional hourly demand floors.
- Manually specified full-flow override hours for scenario testing.
- A piecewise-linear illustrative fan/motor/drive efficiency curve.
- A simplified affinity-law electrical-power estimate.
- Hourly time-of-use energy-cost calculations.
- Aggregate load and peak-kVA comparisons.
- Configurable demand-charge, capital cost, maintenance, operating days, project life, tariff escalation and discount-rate inputs.
- Simple payback and discounted net present value (NPV).
- One-variable-at-a-time sensitivity scenarios.
- Input validation and automated logic tests.
- A separate steady-state, multi-branch ventilation network solver (`vod_v2/ventilation_network.py`), not yet connected to the hourly scenario model or the browser interfaces. See [the solver method](vod_v2/NETWORK_SOLVER_METHOD.md).
- A self-contained browser-based scenario simulator.

The full-flow override is a manually entered scenario flag. It is not connected to sensors, blast systems, worker tracking, emergency logic or operational controls.

## 3. Model method and engineering assumptions

For a simplified comparison, the model estimates electrical input using:

$$
P_{e,2}=P_{e,1}\left(\frac{Q_2}{Q_1}\right)^3
\frac{\eta_1}{\eta_2}
$$

where:

- $P_e$ is electrical input power;
- $Q$ is the airflow ratio or flow rate used by the simplified model; and
- $\eta$ is the combined efficiency value interpolated from the configured illustrative curve.

The cubic relationship is based on the fan affinity-law concept. The efficiency correction attempts to represent part-load fan, motor and drive performance in a simplified way.

**Important limitation:** this calculation does not solve the actual fan operating point against a fan curve and system-resistance curve. It does not calculate pressure distribution, leakage, airway interactions, density effects or the behaviour of multiple interacting fans. Actual fan, motor and VFD curves and measured operating data are required before applying the method to a real installation.

### Illustrative default inputs

| Input | Current example value | What is needed for a real assessment |
|---|---:|---|
| Example fan population | 6 fans | Site fan register and defined study scope |
| Rated electrical input | 75 kW per fan | Nameplate data and measured electrical input |
| Low-flow request | 45% | Site-approved demand scenario |
| Minimum airflow floor | 45% | Heading-specific ventilation assessment and mine approval |
| Low-flow window | 00:00–06:00 | Shift, equipment and ventilation-demand records |
| Combined efficiency curve | 45% at 40% flow to 86% at 100% flow | Manufacturer or measured performance data |
| Power factor | 0.88 | Metered or billed site value |
| Example energy rates | 2.24 / 1.60 / 1.15 BWP/kWh | Applicable mine electricity tariff and bill |
| Demand charge | BWP 0/kVA/month | Applicable tariff and billing method |
| Capital cost | BWP 850,000 | Supplier quotations and installation scope |
| Annual maintenance | BWP 45,000 | Site history or supplier estimate |
| Discount rate / project life | 12% / 5 years | Project-owner-approved assumptions |

These are **illustrative software defaults**, not verified Botswana mine operating data, statutory limits, approved tariff components or supplier quotations. In particular, 45% is not presented as a universal statutory minimum airflow requirement. A safe minimum must be established for the specific workplace and operating conditions by competent mine personnel.

The example energy rates are configurable placeholders. Do not interpret them as a verified BERA TOU 8 tariff schedule or as the tariff applicable to a particular mine. Use the mine's actual tariff schedule and electricity bills, including the correct time blocks, demand-billing interval, power factor treatment and applicable charges.

For more detail, see [Version 2.0 documentation](vod_v2/README.md) and [the technical method](vod_v2/TECHNICAL_METHOD.md).

---

## 4. Illustrative model results

Running the included Version 2.0 Python model with its default example inputs produces the following screening outputs:

| Measure | Version 2.0 model output |
|---|---:|
| Baseline daily energy cost | BWP 17,388.00 |
| Scheduled daily energy cost | BWP 14,769.66 |
| Daily energy-cost saving | BWP 2,618.34 |
| Modelled energy reduction | 21.1% |
| Peak-demand reduction | 0 kVA |
| Monthly demand-charge saving | BWP 0.00 |
| Year-1 net cash flow | BWP 910,693.31 |
| Simple payback | 11.2 months |
| 5-year NPV at 12% | BWP 2,432,845.56 |

These figures are outputs from the model's illustrative assumptions. They are **not measured mine-site savings, a commercial forecast or a guarantee of project performance**. They are sensitive to fan inputs, the efficiency curve, schedule, tariff, operating days, capital cost and maintenance assumptions.

The default scenario does not reduce aggregate peak demand; accordingly, it produces **no demand-charge saving**. It does not demonstrate that a contractual demand threshold can be met or that peak load is capped.

The NPV and payback figures are screening calculations. They do not fully account for tax, financing, depreciation, replacement costs, installation downtime, ramp-up, uncertainty or project-specific risk.

---

## 5. Implemented, in development and requiring validation

### Implemented in Version 2.0

- Scheduled auxiliary-fan energy scenarios.
- User-entered airflow floors and hourly demand floors.
- Simplified fan-power and efficiency calculations.
- Time-of-use energy-cost comparison.
- Basic peak-kVA comparison and configurable demand-charge calculation.
- Simple payback, NPV and illustrative sensitivity analysis.
- Python command-line output, browser simulator and logic tests.

### Measured fan-curve integration

The Python model can now attach a measured fan curve and quadratic system-resistance coefficient to each fan. It solves the full-speed operating point for the baseline, then re-solves the fan/system intersection at each scheduled speed ratio. The resulting electrical input feeds hourly load, energy cost, peak-demand and financial calculations. CSV loading is supported through `vod_v2/fan_performance.py`.

This remains a per-fan quadratic-system approximation. The hourly scenario model does not use the branched network solver, so it does not capture coupled parallel fans or interaction between branches. Neither models leakage changes or actual VFD control. The legacy illustrative fan-power method remains available for fans without measured data.

### Further potential development

- Connecting the network solver to the hourly scenario model and browser interface.
- Validating the network solver against a trusted ventilation package and measured data.
- Adding leakage to the network model.
- Import and validation of measured mine fan, electrical and ventilation-survey data.
- More rigorous tariff and maximum-demand billing calculations using verified mine bills.
- A technically complete surface-level battery energy storage model, if justified by the site case.
- Uncertainty analysis and scenario optimisation using measured site data.

These items should not be interpreted as features already delivered by the current code.

### Requires site data and independent engineering validation

- Actual auxiliary-fan energy savings.
- Safe airflow requirements and acceptable operating schedules.
- Peak-demand reduction under the mine's actual billing rules.
- Post-blast ventilation performance and re-entry decisions.
- Equipment reliability, maintenance impact and implementation cost.
- Commercial payback at a specific mine.

The model does not calculate contaminant clearance time or determine post-blast re-entry time. It must never be used to authorise re-entry.

---

## 6. Safety, regulatory and operational boundary

The model does not include:

- A three-dimensional ventilation solver, or a network calculation within the hourly scenario model.
- Gas concentration, gas dispersion, dust or diesel particulate calculations.
- Blast timing, clearance criteria, contaminant clearance time or re-entry certification.
- Live gas sensors, worker/equipment tracking or heading-occupancy detection.
- Sensor diagnostics, communications failure logic, interlocks or safety-integrity assessment.
- Thermal loads, refrigeration, primary ventilation or complete mine-wide fan interactions.
- A verified mapping of applicable mine regulations or a mine-approved ventilation plan.

Botswana mine ventilation requirements and the mine's approved procedures take precedence over any model input or output. The model is not a substitute for statutory inspections, competent-person measurements, ventilation officers, mine management or safety systems.

Any future operational deployment would require, at minimum, a site-specific engineering design, competent-person review, hazard and failure-mode assessment, fail-safe behaviour, commissioning, management-of-change approval and formal mine authorisation. This repository is currently a simulation and feasibility-screening project only.

---

## 7. Running the model

Python 3.10 or later is recommended. From a terminal:

~~~bash
git clone https://github.com/Setso-crypto/Pako-Aaron-Engineering.git
cd Pako-Aaron-Engineering
python vod_v2/vod_model.py
~~~

Run the automated tests:

~~~bash
cd vod_v2
python -m unittest discover -s tests -v
~~~

Open [vod_v2/index.html](vod_v2/index.html) in a modern browser to use the interactive scenario simulator. The core Python model uses the standard library; see [vod_v2/requirements.txt](vod_v2/requirements.txt).

---

## 8. Repository structure

~~~text
Pako-Aaron-Engineering/
├── README.md
├── LICENSE
├── app.py                       # Streamlit interface
└── vod_v2/
    ├── vod_model.py             # Current Version 2.0 model
    ├── fan_performance.py       # Measured fan curve/system curve solver
    ├── ventilation_network.py   # Multi-branch network solver
    ├── NETWORK_SOLVER_METHOD.md # Network solver method
    ├── index.html               # Browser-based simulator
    ├── README.md                # Version 2.0 documentation
    ├── TECHNICAL_METHOD.md      # Method and validation plan
    ├── SITE_DATA_TEMPLATE.csv   # Starter data-collection template
    ├── requirements.txt
    └── tests/
        ├── test_vod_model.py
        ├── test_fan_performance.py
        └── test_ventilation_network.py
~~~

Use the Version 2.0 entry point shown above.

---

## 9. Suggested supervised pilot data

A future site assessment would require mine-approved access to, and review of, information such as:

1. Fan register, make/model, duty, motor rating, VFD details and maintenance condition.
2. Manufacturer fan curves and motor/VFD efficiency information.
3. Measured fan electrical power, current, speed, pressure and airflow at representative operating points.
4. Ventilation surveys by heading, including air quantity, pressure, leakage and duct condition.
5. Shift rosters, worker/equipment locations and diesel equipment schedules.
6. Approved blasting schedules, clearance procedures and ventilation-officer-defined override requirements.
7. Relevant gas, dust and diesel particulate monitoring data and site action limits.
8. Electricity bills, applicable tariff schedule, power factor and demand-billing method.
9. Supplier quotations, installation scope, downtime and maintenance estimates.
10. Site engineering, safety and management-of-change approvals.

A sensible first step is a supervised baseline study using existing records and measurements. The mine should determine the scope, monitoring period and acceptance criteria.

---

## 10. Licensing

This project is distributed under the [GNU General Public License v3.0](LICENSE).

Copyright (c) 2026 Pako Aaron.


## Streamlit application

A browser-based interface is being introduced for configuring fan schedules, electricity tariffs and financial assumptions, then running the existing per-fan VoD scenario model.

- Application entry point: [app.py](app.py)
- Setup and deployment notes: [STREAMLIT_APP.md](STREAMLIT_APP.md)
- Install dependencies: `pip install -r requirements.txt`
- Run locally: `streamlit run app.py`

This interface is a scenario-screening tool, not a mine-wide ventilation network solver or safety/control system. Use synthetic data in public demonstrations; mine data requires explicit permission and an approved secure environment.
