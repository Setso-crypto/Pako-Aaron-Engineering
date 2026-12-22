# Botswana Electricity Tariff Specification for the VoD Model

**Status:** Research specification — not yet a verified customer tariff schedule  
**Prepared:** 22 December 2026  
**Scope:** Botswana electricity-cost modelling for underground mine ventilation-on-demand (VoD) scenarios

## 1. Purpose

This document defines the tariff information and calculation rules required before the VoD model can estimate electricity expenditure credibly for a Botswana mine.

The tariff engine must calculate bills from configurable tariff components. It must not hardcode a single average tariff as though that value were the customer's complete bill rate. It must also distinguish the ventilation system's incremental contribution to a mine's demand charge from the mine's total billed maximum demand.

This is a research and decision-support specification. It is not a substitute for a customer's BPC supply agreement, approved tariff schedule, meter data, or professional review.

## 2. Official regulatory information reviewed

The following official BERA publications were available on 22 December 2026:

### 2.1 Approved 2026/27 adjustment

BERA's public statement dated 13 July 2026 announced a uniform 9% increase across consumer categories, effective from 00:01 on 1 August 2026. For Large Power Users, it also announced:

- Maximum demand is determined using a six-month window instead of twelve months.
- Maximum demand is charged in kVA instead of kW.

Source: [BERA — Adjustment of BPC Electricity Tariffs for the 2026/27 Financial Year (13 July 2026)](https://www.bera.co.bw/downloads/Electricity/BPC%202026-27%20Tariff%20Application%20-%20Public%20Notice/Press%20Release%20-%20Electricity%20Tariff%20Adjustments%20For%202026_27%20-%20signed.pdf)

**Implementation caution:** The statement does not, by itself, provide the complete mining-customer tariff schedule or explain every detail of the six-month maximum-demand calculation. The engine must not assume whether this is a rolling historical lookback, a ratchet, a reset rule, or another billing convention without the applicable BPC tariff schedule or customer bill.

### 2.2 Published average mining tariff

BERA's public notice for the 2027/28 application reports the following average category values:

| Customer category | 2026/27 average tariff | BPC proposed 2027/28 average tariff |
|---|---:|---:|
| Mining | P1.75/kWh | P2.36/kWh |

These are **average category tariffs**, not a verified line-item energy rate for a specific mine's account. They must not be used as the mine's full marginal cost or as a substitute for the customer's tariff schedule.

Source: [BERA — Public Notice and Invitation for Comments on BPC's Proposed 2027/28 Tariff Increase (16 November 2026)](https://www.bera.co.bw/downloads/Electricity/PUBLIC%20NOTICE%20-%20BPC%20TARRIF%20APPLICATION%20EDITED%20-%20unsigned.pdf)

### 2.3 2027/28 proposal status

The same BERA notice states that BPC's proposed average 33% adjustment had **not been approved** when the notice was issued. The proposed average mining tariff of P2.36/kWh must therefore be treated as a scenario input only, not an approved 2027/28 rate.

Source: [BERA — Public Notice, 16 November 2026](https://www.bera.co.bw/downloads/Electricity/PUBLIC%20NOTICE%20-%20BPC%20TARRIF%20APPLICATION%20EDITED%20-%20unsigned.pdf)

### 2.4 Official source index

BERA's electricity regulation page lists the 2026/27 adjustment press release and the 2027/28 consultation documents:

[BERA — Electricity Regulation and tariff documents](https://www.bera.co.bw/electricity.php)

## 3. What is confirmed, provisional, and unknown

| Item | Current evidence | Model treatment |
|---|---|---|
| 2026/27 across-category adjustment | 9%, effective 1 August 2026 | Context only; do not apply a second 9% uplift to rates already taken from the revised schedule |
| Large Power User demand unit | kVA | Support kVA demand-charge calculation |
| Maximum-demand determination window | Six months instead of twelve months | Configurable rule; exact calculation needs tariff/bill confirmation |
| 2026/27 average mining tariff | P1.75/kWh | Reference benchmark only; not a customer-specific energy rate |
| 2027/28 proposed average mining tariff | P2.36/kWh | Optional scenario only; clearly labelled proposed/unapproved |
| Exact mine energy charge | Not established from the public notice | Required input from approved schedule or mine bill |
| Exact mine demand charge (P/kVA) | Not established from the public notice | Required input from approved schedule or mine bill |
| Fixed monthly charge | Not established | Required input if applicable |
| Levy or other bill components | Not established | Required input; do not assume |
| Time-of-use periods and rates for the mine | Not established by the sources reviewed | Disabled unless confirmed by the applicable tariff |
| Power-factor penalties or incentives | Not established | Configurable only after documentary confirmation |
| Demand interval, coincident-demand rules, ratchets and exclusions | Not fully established | Must be confirmed from meter/billing documentation |

## 4. Required customer and tariff evidence

Before claiming that the model represents a real Botswana mine tariff, obtain the following, preferably for at least 12 consecutive billing months:

1. The mine's applicable BPC tariff schedule and customer tariff classification.
2. A redacted electricity bill showing the tariff components, units, billing period, billed kWh, billed maximum demand (kVA), and any adjustments.
3. The applicable definition of maximum demand, including measurement interval and the six-month rule announced by BERA.
4. Interval meter data (ideally 15-minute or the actual meter interval) for whole-site active power (kW), apparent power (kVA), power factor, and energy.
5. If available, separate ventilation-fan feeder data, including fan kW/kVA, operating speed, and timestamps.
6. Any power-factor, reactive-energy, seasonal, time-of-use, minimum-bill, or other contractual provisions.

All mine data must be obtained with permission and anonymised before being placed in this repository. If customer data cannot be obtained, the study must label its tariff inputs as illustrative scenarios and must not claim a mine-specific bill validation.

## 5. Functional requirements for the tariff engine

The tariff engine should be independent of the ventilation network solver. Its first version should accept a structured tariff configuration and a billing-period load profile.

### 5.1 Configurable tariff components

At minimum, support:

- Energy charge in Pula/kWh.
- Maximum-demand charge in Pula/kVA.
- Fixed charge in Pula per billing period.
- Explicit per-kWh levies or other documented variable charges.
- Optional time-of-use periods and rates, but only when the customer's schedule confirms them.
- Configurable billing-period duration and demand calculation method.
- Explicit power-factor treatment only where the applicable tariff requires it.

Do not silently infer missing charges. A missing component should be treated as zero only when the tariff configuration explicitly says that the component is not applicable; otherwise raise a clear validation error or mark the bill estimate incomplete.

### 5.2 Minimum input data

**Tariff configuration**

- tariff name and customer class;
- effective-from and effective-to dates;
- currency (BWP);
- energy rate(s), units and optional time bands;
- demand rate (P/kVA), if applicable;
- fixed charge (P/billing period), if applicable;
- levies and their calculation basis;
- demand measurement interval and billing rule;
- demand lookback/window settings, once verified;
- source document, source date, and verification status.

**Load profile**

- timestamp with timezone;
- interval duration;
- interval energy (kWh) or average active power (kW);
- apparent power (kVA), if measured;
- power factor, if measured;
- optional ventilation subsystem identifier and fan operating state.

Prefer measured kVA for demand billing. If kVA is calculated from kW and power factor, record that it is an estimate and only do so when the values refer to the same measurement interval and the applicable billing method permits it.

## 6. Calculation framework

For a simple tariff with a flat energy rate and a demand charge:

```
Energy charge (P) = billing-period energy (kWh) × energy rate (P/kWh)

Demand charge (P) = billed maximum demand (kVA) × demand rate (P/kVA)

Estimated bill (P) = energy charge
                   + demand charge
                   + fixed charge
                   + documented levies/adjustments
```

For time-of-use billing, if confirmed:

```
Energy charge (P) = sum over tariff periods [
    energy in period (kWh) × applicable period rate (P/kWh)
]
```

For an interval with measured active power and power factor:

```
Apparent power (kVA) = active power (kW) / power factor
```

This relationship is valid for the corresponding interval when power factor is represented consistently. It must not be used to reconstruct a billing maximum demand from a monthly average power factor.

### 6.1 Demand-charge attribution to ventilation

A ventilation-only model cannot determine the mine's billed maximum demand in isolation. The mine's other plant loads may set the billing peak.

Where whole-site interval data are available, calculate two aligned profiles:

- baseline whole-site demand without the proposed VoD intervention;
- counterfactual whole-site demand with the proposed VoD schedule.

Apply the confirmed billing-demand rule to both profiles. The difference in demand charges is the estimated demand-charge impact attributable to the intervention.

If whole-site data are unavailable, report the ventilation subsystem's peak kVA separately and do not present it as the mine's billed maximum demand or as a verified demand-charge saving.

## 7. Verification and test requirements

The implementation must include independent unit tests using hand-calculated examples. Tests should cover:

1. Flat energy-only tariff.
2. Energy plus fixed charge.
3. Energy plus kVA demand charge.
4. Explicit levy calculation.
5. Time-of-use calculation with synthetic periods (only as a generic capability test).
6. Missing or invalid tariff inputs.
7. Billing-period boundary handling and timezone consistency.
8. Maximum-demand calculation using synthetic interval data.
9. A configurable six-month demand rule, tested only after its exact interpretation is supplied.
10. A paired whole-site baseline/counterfactual profile demonstrating that a ventilation load reduction does not necessarily reduce billed maximum demand if another site load sets the peak.

Each test should state its inputs, expected intermediate values, expected bill, and units. Do not validate the engine by comparing its output only with itself.

## 8. Recommended development sequence

1. Obtain the approved tariff schedule or a redacted mine bill.
2. Finalise the tariff configuration schema and units.
3. Implement a simple flat energy + demand + fixed-charge calculator.
4. Add levies and optional time bands behind explicit configuration.
5. Add the demand-window logic only after its billing interpretation is confirmed.
6. Write hand-calculated unit tests and run them in GitHub Actions.
7. Connect the tariff engine to VoD scenario outputs.
8. Compare baseline and optimised whole-site bills where interval data permit.
9. Document uncertainty and scenario assumptions in every results export.

## 9. Research and reporting boundaries

- Do not call P1.75/kWh the mine's actual energy rate without the customer's tariff schedule.
- Do not use the proposed P2.36/kWh as an approved tariff.
- Do not assume Botswana mining customers are billed on conventional peak/standard/off-peak time-of-use periods without documentary evidence.
- Do not assume the 6-month maximum-demand rule means a particular ratchet or rolling-peak formula until verified.
- Do not claim demand-charge savings from a ventilation-only peak if the whole-site coincident load is unknown.
- Clearly separate measured data, official tariff inputs, synthetic inputs, and analyst assumptions.
- The software remains a research decision-support prototype, not a statutory billing engine or mine operational control system.

## 10. Open questions for BPC / mine energy personnel

1. What is the exact current tariff code and approved line-item schedule for the mine?
2. What are the energy rate, demand rate, fixed charge, and applicable levies?
3. What meter interval defines maximum demand?
4. Precisely how is the six-month maximum-demand window applied?
5. Is the billed demand based on measured kVA, and how are power factor and reactive power treated?
6. Are any time-of-use periods applicable to this customer?
7. Are there minimum-demand, ratchet, seasonal, or contractual provisions?
8. Can anonymised whole-site interval data and ventilation feeder data be made available for research?

---

## References

1. Botswana Energy Regulatory Authority (BERA). (13 July 2026). *Adjustment of Botswana Power Corporation (BPC) Electricity Tariffs for the 2026/27 Financial Year*. [Official PDF](https://www.bera.co.bw/downloads/Electricity/BPC%202026-27%20Tariff%20Application%20-%20Public%20Notice/Press%20Release%20-%20Electricity%20Tariff%20Adjustments%20For%202026_27%20-%20signed.pdf).
2. Botswana Energy Regulatory Authority (BERA). (16 November 2026). *Public Notice and Invitation for Public Comments: BPC's Proposed Electricity Tariff Increase for the 2027/2028 Financial Year*. [Official PDF](https://www.bera.co.bw/downloads/Electricity/PUBLIC%20NOTICE%20-%20BPC%20TARRIF%20APPLICATION%20EDITED%20-%20unsigned.pdf).
3. Botswana Energy Regulatory Authority (BERA). *Electricity Regulation — official tariff document index*. [Official webpage](https://www.bera.co.bw/electricity.php).
