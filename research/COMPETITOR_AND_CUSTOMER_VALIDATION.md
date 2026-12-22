# Competitor and Customer Validation — Botswana and South Africa

**Status:** desk-research baseline, 22 December 2026  
**Purpose:** identify credible customer problems and testable commercial hypotheses for the Underground Mine Ventilation-on-Demand (VoD) research prototype.

> This is not a market-size study, customer interview evidence, engineering advice, or proof that a mine lacks existing systems. Public product descriptions are vendor claims. Confirm all commercial, technical and regulatory details directly before relying on them.

## 1. Executive conclusion

The most defensible entry point is **independent, read-only ventilation energy and VoD feasibility assessment**, followed—only where a customer demonstrates value—by recurring monitoring and decision support.

Do not position the product as a cheaper replacement for Ventsim CONTROL or VUMA. Both vendors already advertise substantial ventilation simulation, monitoring, optimisation and/or control capabilities. A credible differentiator to investigate is a transparent, data-led pre-investment assessment that reconciles actual mine data, fan performance and the customer's real electricity billing rules, and that can work alongside existing ventilation software.

The opportunity is **plausible but unvalidated**. Public sources establish that there are underground mining operations, contractors and sophisticated ventilation-software offerings in the region. They do not establish willingness to pay, unmet demand, price points, or that a particular mine lacks an adequate system.

## 2. Competitor landscape

| Provider / product | Publicly described capability | Implication for this project |
|---|---|---|
| Howden / Ventsim DESIGN | 3D ventilation design and testing including airflow, pressure, heat, gases, power and fire-related information. | Our current 2D steady-state network solver is much narrower; do not compete on full ventilation design. |
| Howden / Ventsim CONTROL | VoD monitoring, automation, optimisation and remote control; vendor advertises safety-driven airflow adjustment and energy savings. | Fan scheduling and VoD alone are not unique. Position initial product as independent pre-deployment analysis, not control replacement. |
| Howden / Duct Calculator | Standalone and DESIGN-integrated duct/fan performance calculations, fan-curve import, airflow, pressure and leakage modelling. | A simple duct leakage calculator is not a defensible standalone differentiator. |
| BBE / VUMA-network 5.0 | Underground network simulation covering airflow, thermodynamic behaviour, heat/cooling, gases including DPM, dust, blast clearance, fire and escape planning; vendor lists energy optimisation and fault-finding use cases. | Strong regional competitor/reference tool. Benchmark our solver against suitable analytical cases and, if access permits, a trusted package. |
| BBE / VUMA-live | Real-time monitoring, SCADA data ingestion, calibrated-model comparison, environmental prediction, daily reporting, alarms, blast tracking and emergency planning. | Do not claim regional mines lack live ventilation monitoring. A separate read-only energy-cost audit may complement it. |
| Specialist engineering consultancies | Regional providers advertise ventilation simulation, VoD, automation, audits, surveys, fan selection and use of Ventsim/VUMA. | The service competes with consultants as well as software vendors. A registered/experienced ventilation professional may be a partner, not just a competitor. |

### Pricing evidence and unknowns

- Ventsim's public site directs customers to request a quotation, free evaluation or educational licensing; no reliable public enterprise CONTROL price was established in this review.
- VUMA's public site has a pricing page describing once-off licence and annual maintenance charges, with prices excluding VAT/GST and US-dollar prices. The page's price values were not extractable in this review. VUMA's general site also describes a free full version of VUMA-network; reconcile the exact version, licence scope, commercial use and maintenance terms directly with BBE before comparing costs.
- Do not repeat the claim that enterprise VoD necessarily requires a six-figure budget. We have no verified price evidence for that statement.

Sources:
- https://ventsim.com/ventsim-control-ventilation-on-demand/
- https://ventsim.com/
- https://ventsim.com/ductcalculator-2/
- https://www.vuma3d.com/vuma-network/
- https://www.vuma3d.com/vuma-live/
- https://www.vuma3d.com/about-us/
- https://www.vuma3d.com/vuma-network-5-0-pricing/
- https://prysm.co.za/

## 3. Addressable customer segments and public evidence

### Botswana

**Khoemacau (MMG / Zone 5 and expansion areas):** a current underground copper-silver operation in the Kalahari Copper Belt. MMG reports more than 2,200 on-site employees and contractors. JCHX was awarded a five-year underground mining contract from July 2025. In June 2026, Sandvik announced a major underground equipment order for the operation, including digital monitoring and automation solutions. This establishes a substantial underground operating ecosystem and contractor interface; it does **not** prove a ventilation-energy gap or that the mine is a suitable first customer.

**Jwaneng Underground Project (Debswana / Redpath):** a major underground development project. Redpath's published scope includes shaft sinking, mine development, underground construction and ventilation infrastructure. Public project reporting in May 2026 described evaluation of sophisticated VoD, tracking, digital-twin and fibre-optic monitoring technologies, with first underground production planned after the open-pit transition in the 2030s. This is better treated as a **future design/pre-capex stakeholder ecosystem**, not an assumed operating auxiliary-fan audit customer today. Procurement and design decisions may already be underway.

### South Africa

The South African Department of Mineral and Petroleum Resources' public operating-mine directories list numerous underground operations. Examples include:
- North West: Rustenburg/Implats, Marikana/Sibanye-Stillwater, Mooinooi/Northam, Zondereinde/Northam, Bathopele and Karee.
- Gauteng: Mponeng, Moab Khotsong, Driefontein, Kloof, Modder East, South Deep and Cullinan.
- Limpopo: Marula, Modikwa, Two Rivers and Palabora.
- Free State: Beatrix, Tshepong, Bambanani, Target and Kopanang.

These directories establish possible customer categories, not their ventilation systems, energy bills, procurement needs or current VoD maturity. Validate each site individually; do not approach a mine on the assumption it is a mid-tier or underserved operator.

Sources:
- https://www.mmg.com/operations/khoemacau/
- https://www.mmg.com/investors/news-centre/jchx-wins-major-contract-at-mmgs-khoemacau-copper-mine/
- https://www.home.sandvik/en/news-and-media/news/2026/06/sandvik-wins-major-order-for-khoemacau-copper-mine-in-botswana/
- https://www.redpathmining.com/en/projects//show//jwaneng-mine
- https://www.miningweekly.com/article/jwaneng-underground-project-botswana-update-2026-05-08
- https://www.dmpr.gov.za/Branches/Mining-Minerals-Petroleum-Policy-Development/Operating-Mines/Provinces/North-West
- https://www.dmpr.gov.za/Branches/Mining-Minerals-Petroleum-Policy-Development/Operating-Mines/Provinces/Gauteng-Operating-Mines
- https://www.dmpr.gov.za/Branches/Mining-Minerals-Petroleum-Policy-Development/Operating-Mines/Provinces/Limpopo-Operating-Mines
- https://www.dmpr.gov.za/Branches/Mining-Minerals-Petroleum-Policy-Development/Operating-Mines/Provinces/Free-State-Operating-Mines

## 4. Customer hypotheses to test

| Hypothesis | Evidence needed | Disconfirming evidence |
|---|---|---|
| Some mines cannot justify a full VoD investment without an independent business case. | Recent capex proposals, audit requests, decision criteria, current engineering workflow. | Existing vendor/consultant already supplies a trusted independent assessment at acceptable cost. |
| Fan, shift and meter data are fragmented, making energy savings difficult to verify. | Anonymised CSV/Excel exports, data dictionary, sample shift sheets, reconciliation time. | Data are already integrated and routinely analysed. |
| Auxiliary/development ventilation contains avoidable operating hours or inefficient operating points. | Fan register, measured fan curves, operating hours, airflow/pressure surveys, power readings, approved ventilation requirements. | Fans already run to tight schedules or energy waste is immaterial relative to production/safety constraints. |
| Actual tariff rules materially change the financial ranking of VoD schedules. | Applicable supply tariff, redacted bills, interval meter data, demand measurement rules and power-factor treatment. | Energy cost is immaterial, tariff is flat, or other site loads dominate the demand peak. |
| A read-only tool can complement Ventsim/VUMA and current SCADA rather than replace them. | Existing software stack, exports/APIs, cyber-security policy, staff workflow and user acceptance. | Existing software already performs the same audit and reporting workflow at low marginal cost. |
| Contractors can sponsor or facilitate a pilot. | Contractor's authority over fans/data, contract boundary, mine approval and budget holder. | Mine retains all authority and contractors cannot provide data or approve trials. |

## 5. Who to interview

Start with problem owners, not procurement alone:
1. Mine ventilation officer / ventilation engineer.
2. Energy manager or electrical engineer responsible for demand and energy bills.
3. Section engineer / production engineer responsible for development headings and auxiliary fans.
4. Mine engineering manager or technical services manager.
5. Underground development contractor project manager / engineering manager.
6. Finance or capital-project analyst who reviews payback and NPV.
7. Independent ventilation consultant and fan/drive supplier.

Potential Botswana discovery conversations include the Khoemacau technical/ventilation and energy teams, JCHX's site engineering interface, and Redpath's Jwaneng project engineering interface. These are **research targets, not confirmed leads or customers**. In South Africa, build a shortlist from the official DMPR mine directories and approach through professional introductions, university supervisors, MVSSA networks and suppliers.

## 6. Interview guide (20–30 minutes)

1. How are auxiliary and main fan operating hours currently recorded?
2. Which fan and airflow measurements are collected, at what interval, and who owns them?
3. How are shift changes, blasts, equipment movements and re-entry decisions reflected in ventilation plans?
4. What information is needed to approve a VoD or fan-retrofit capex proposal?
5. How are energy charges and maximum demand currently allocated to ventilation?
6. Can the team reconcile fan-level energy data with the whole-site meter and invoice?
7. What tools are currently used (Ventsim, VUMA, SCADA, spreadsheets, CMMS, historian)?
8. Which tasks are still manual, repetitive or difficult to audit?
9. What has prevented a previous energy-efficiency or VoD proposal from proceeding?
10. Would a read-only independent analysis be useful? What evidence, format and professional sign-off would it require?
11. Who would own the budget and approve sharing anonymised data?
12. What would make the analysis untrustworthy or unusable?

Do not ask only whether the person "likes the idea". Ask for examples of a recent decision, actual workflow, time spent, data fields, current supplier and budget route.

## 7. Recommended first offer

**Working offer:** Independent Auxiliary Ventilation Energy & VoD Feasibility Assessment.

Initial scope:
- Review an agreed fan register and available fan curves.
- Analyse a defined period of operating-hour and energy data.
- Reconcile tariff assumptions to the customer's actual supply documents and redacted bills.
- Identify data-quality gaps and distinguish measured values from assumptions.
- Screen a small number of engineer-approved operating scenarios.
- Quantify energy and bill outcomes separately, including demand-charge attribution only where whole-site interval data support it.
- Provide low/base/high sensitivity cases and a list of further measurements required.

Deliverable:
- Technical findings and assumptions register.
- Fan-by-fan opportunity register.
- Baseline versus scenario energy and cost comparison.
- Data-confidence grades and sensitivity analysis.
- Implementation prerequisites, safety dependencies and next-measurement plan.

Boundaries:
- Read-only; no PLC/VFD writes or automatic control.
- No statutory compliance certification, airflow approval, blast-clearance decision or re-entry authorisation.
- No guaranteed savings.
- No claim that the assessment is independent of vendors unless conflicts and data access are disclosed.
- Any engineering sign-off must be performed by a suitably qualified and legally authorised professional under the relevant jurisdiction and engagement scope.
- Customer data must be handled in an approved secure environment; do not put mine bills, SCADA exports or fan curves in a public GitHub repository or public Streamlit deployment.

## 8. Pilot qualification checklist

Do not accept a pilot until the sponsor can confirm:
- Written permission from the mine/operator and relevant contractor.
- Named technical owner and budget owner.
- Agreed pilot boundary (fan group, headings, level, period).
- Approved operating and ventilation constraints supplied by the mine's competent personnel.
- Meter data resolution, timezone, units, missing-data policy and tariff demand interval.
- Fan nameplate data and measured curves or a clear plan to measure them.
- Airflow and pressure survey data with instrument calibration/uncertainty.
- Baseline period representative of the production schedule.
- Secure data-transfer and retention rules.
- Agreed acceptance criteria and report format.

A 30-day dataset may be a useful initial screening sample, but it is not automatically sufficient to represent monthly billing, seasonal changes, production cycles, historical demand windows or unusual events.

## 9. Commercial assumptions to validate (do not invent prices yet)

Before publishing a price list, interview at least:
- 5 mine ventilation/technical-services professionals;
- 3 mine energy/electrical/finance professionals;
- 3 contractor or equipment/service-provider representatives;
- 2 independent ventilation consultants.

Record whether they would pay for:
- a one-off diagnostic;
- a deeper engineering feasibility study;
- monthly data-quality and savings verification;
- an integration or custom reporting project.

Ask for their current spend or procurement route where they are willing to share it. Do not infer willingness to pay from positive feedback. A paid, tightly scoped pilot is the strongest early signal.

## 10. Strategic recommendation

1. Complete and validate the academic engineering core first: fan curve, multi-branch solver, laboratory verification, tariff engine and constrained optimisation.
2. Treat Ventsim and VUMA as benchmarks and potential interoperability partners, not products we can dismiss.
3. Validate one real operational pain point through interviews and anonymised data before adding more features.
4. Build the audit workflow as a read-only product around verified data, transparent assumptions and reproducible reports.
5. Only later consider retrofit hardware, real-time monitoring or closed-loop control after the technical, regulatory, cybersecurity, liability and insurance requirements are understood.

**Working positioning statement:**  
*An independent, read-only decision-support service that helps underground mine teams test the technical and financial case for ventilation energy improvements using their own fan, operating, meter and tariff data—alongside, not instead of, their existing ventilation design and control systems.*
