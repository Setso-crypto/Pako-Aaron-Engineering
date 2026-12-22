# Botswana Tariff Engine — Method and Usage

## Purpose

`tariff_engine.py` provides a standalone, configurable electricity-bill calculator for the VoD research prototype. It accepts user-supplied tariff rates and measured or synthetic interval load data. It contains **no hardcoded BPC tariff rates**.

The engine is a research calculation module. It is not an official BPC billing implementation, a statutory tariff interpretation, or a substitute for the mine's supply agreement and invoices.

## Implemented components

- Flat energy charge (BWP/kWh).
- Optional daily time bands with separate energy rates, activated only when the user supplies a documented tariff schedule.
- Maximum-demand charge (BWP/kVA) based on the maximum kVA in the supplied interval profile.
- Optional fixed billing-period charge.
- Explicit levies calculated either per kWh or as a fraction of energy charges.
- Optional measured billed-demand override for invoice reconciliation.
- Baseline versus VoD scenario comparison using aligned whole-site interval profiles.

## Demand calculation and limits

For each interval, demand is taken from measured apparent power (kVA), where supplied. If kVA is not available, the module can estimate it from active power and power factor:

```
apparent power (kVA) = active power (kW) / power factor
```

The calculation requires interval-level data. A monthly average power factor must not be used to reconstruct interval kVA.

The first implementation calculates the maximum demand within the supplied billing-period profile. It does **not** implement the BERA-announced six-month Large Power User demand window, a ratchet, or any historical lookback. The precise billing interpretation must be confirmed from the applicable BPC schedule or customer invoice before such logic is added.

The `billed_demand_kva_override` option is intended for reconciliation against an already verified billed-demand figure. It should not be used to manufacture a counterfactual demand saving.

## Whole-site demand attribution

A fan-only profile cannot establish the mine's billed maximum demand. Other plant loads may set the site's coincident peak.

For demand-charge impact, supply two aligned **whole-site** profiles:
- baseline site demand;
- counterfactual site demand with the VoD intervention.

The comparison applies the same configured tariff to both. If whole-site interval data are unavailable, report fan kVA separately and do not claim it is the mine's billed maximum demand.

## Minimal example

```python
from datetime import datetime, timezone

from tariff_engine import LoadInterval, TariffConfig, calculate_bill

tariff = TariffConfig(
    name="Illustrative mine tariff",
    flat_energy_rate_per_kwh=1.80,
    demand_rate_per_kva=150.0,
    fixed_charge_per_period=0.0,
)

intervals = [
    LoadInterval(
        timestamp=datetime(2026, 8, 1, 8, tzinfo=timezone.utc),
        energy_kwh=250.0,
        apparent_power_kva=320.0,
    ),
    LoadInterval(
        timestamp=datetime(2026, 8, 1, 9, tzinfo=timezone.utc),
        energy_kwh=240.0,
        apparent_power_kva=305.0,
    ),
]

bill = calculate_bill(intervals, tariff)
print(bill.total)
```

The values above are illustrative only. They are not published or approved BPC customer rates.

## Run tests

From the `vod_v2` directory:

```bash
python -m unittest discover -s tests -v
```

The tariff engine tests use hand-calculated synthetic examples. They verify energy, demand, fixed charges, levies, time bands, input validation, and a whole-site case where reduced ventilation demand does not change the site maximum because another load sets the peak.

## Future work (after documentary verification)

1. Add the exact six-month demand calculation once its interpretation is confirmed.
2. Add customer-specific tariff effective dates and versioned source documents.
3. Add invoice reconciliation against redacted bills.
4. Integrate the engine with hourly VoD schedules and whole-site interval data.
5. Add uncertainty and sensitivity reporting for missing or estimated meter inputs.
