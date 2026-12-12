# Underground Mine Ventilation on Demand (VoD) Techno-Economic Optimization Engine

## Project Overview
This repository contains a quantitative, data-driven software framework that models the integration of automated ventilation controls within underground mine networks. The engine combines fluid dynamics constraints, equipment efficiency curves, and statutory utility regulations to optimize energy consumption, reduce peak demand penalties, and evaluate capital returns.

The model is configured using the **Botswana Energy Regulatory Authority (BERA) 2026/27 Time-of-Use (TOU 8)** industrial electricity pricing schedule to quantify the financial impact of transitioning from static, continuous fan operation to programmatic Ventilation-on-Demand (VoD).

---

## Core Problem Statement
Total mine ventilation systems (primary surface fans, cooling, and secondary networks) frequently consume **40–50%** of an underground mine's total electrical baseline. Within that network, continuously running **secondary/auxiliary fans** at 100% capacity—regardless of shift schedules, equipment occupancy, or blasting cycles—represents the highest-waste, fastest-ROI target for automated curtailment.

---

## Technical Architecture & Methodology

### 1. Fluid Dynamics & Equipment Efficiency Engine
The script models fan power demand using the cubic affinity law adjusted for real-world **VFD/motor part-load efficiency losses** and **statutory minimum airflow floors** (required for gas dilution and diesel particulate clearance):

$$\frac{P_2}{P_1} = \left(\frac{Q_2}{Q_1}\right)^3 \cdot \frac{\eta_1}{\eta_2}$$

* **Pragmatic Underground Control:** Informed by Southern African underground VoD deployments—where delicate electronics face high failure rates in hot, dusty headings—the architecture separates **continuous VFD modulation** (for clean surface/main booster stations) from **ruggedized two-speed switching and automated damper control** (for secondary underground auxiliary fans).
* **Operational Curtailment:** Shifting non-critical auxiliary airflow to **45% of peak capacity** during low-occupancy windows reduces real-world fan electrical draw to approximately **14–18% of continuous baseline output** (accounting for static airway resistance and motor part-load efficiency).

### 2. Commercial & Tariff Optimization Layer
* **Statutory Utility Framework:** Modeled against BERA TOU 8 industrial tariff classifications, accounting for Standard, Peak, and Off-Peak energy blocks alongside monthly Maximum Demand (kVA) charges.
* **Surface Microgrid Peak Shaving:** Integrates an optional **surface-level substation Battery Energy Storage System (BESS)** module for peak-demand shaving during BERA Peak windows, avoiding underground lithium-ion fire-safety hazards while aligning with hybrid solar-grid mining infrastructure.
* **Capital Budgeting Metrics:**
  * **Net Present Value (NPV):** Evaluates upfront automation CAPEX against net cash flows over a 5-year asset lifecycle at a 12% discount rate.
  * **Payback Period Estimation:** Calculates exact capital recovery timelines based on net monthly tariff and demand savings.

---

## Field Audit & Regional Alignment
* **Benchmarked Against Southern African Operations:** Targets auxiliary ventilation energy reductions in line with documented Southern African VoD pilots (~35–41% auxiliary energy savings and faster post-blast re-entry times).
* **Tailored for Botswana's Underground Transition:** Built to support energy-efficiency feasibility studies for expanding and transitioning underground copper and diamond operations in Botswana.
* **Site-Log Ready:** Designed to ingest shift schedules and logged fan current/power profiles for rapid field auditing.

---

## Performance Analysis & Visualizations
Evaluating a representative multi-shift underground auxiliary fan network against BERA TOU 8 tariffs yields the following baseline performance metrics:

* **Baseline Traditional Opex:** BWP 15,471.00 / Day
* **Optimized VoD Opex Engine:** BWP 13,162.82 / Day
* **Net Daily Energy Savings:** BWP 2,308.18 / Day
* **Estimated Monthly Energy Savings (30.5-Day Cycle):** BWP 70,399.47 / Month
* **Maximum Demand (kVA) Spike Management:** Peak load capped within contractual thresholds via BERA Peak-window curtailment
* **Estimated Payback Horizon:** 12.8 Months
* **5-Year Asset Net Present Value (NPV @ 12%):** BWP 2,024,426.32

![VoD Performance Optimization Dynamics](vod_savings_chart.png)

---

## Deployment & Replication Steps
To execute the simulation model locally, clone the repository and run the script from your terminal:

```bash
git clone https://github.com
cd Pako-Aaron-Engineering
python vod_model.py
```

### Repository Structure
* `vod_model.py` — Core techno-economic simulation, tariff engine, and financial metrics calculator.
* `vod_savings_chart.png` — Multi-panel output visualization comparing baseline vs. VoD load profiles and cumulative cash flow.
* `README.md` — Technical documentation and methodology overview.

---

## Author & Licensing
**Pako Aaron** — BEng (Hons) Mechanical & Energy Engineering Candidate (BIUST)

Copyright (c) 2026. Licensed under the GNU General Public License v3.0 (GPL-3.0). Open for academic, technical, and industry evaluation.
