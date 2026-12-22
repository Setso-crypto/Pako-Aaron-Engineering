import unittest
from datetime import datetime, timezone, timedelta

from tariff_engine import (
    Levy,
    LoadInterval,
    TariffConfig,
    TimeBand,
    calculate_bill,
    compare_scenarios,
)


class TariffEngineTests(unittest.TestCase):
    def interval(self, hour, energy, kva=None, kw=None, pf=None):
        return LoadInterval(
            timestamp=datetime(2026, 8, 1, hour, tzinfo=timezone(timedelta(hours=2))),
            energy_kwh=energy,
            apparent_power_kva=kva,
            active_power_kw=kw,
            power_factor=pf,
        )

    def test_flat_energy_only_bill(self):
        tariff = TariffConfig(name="Flat", flat_energy_rate_per_kwh=1.50)
        result = calculate_bill([self.interval(8, 100)], tariff)
        self.assertAlmostEqual(result.energy_charge, 150.0)
        self.assertAlmostEqual(result.total, 150.0)
        self.assertAlmostEqual(result.energy_kwh, 100.0)

    def test_fixed_charge_is_added(self):
        tariff = TariffConfig(
            name="Fixed", flat_energy_rate_per_kwh=2.0,
            fixed_charge_per_period=125.0,
        )
        result = calculate_bill([self.interval(8, 10)], tariff)
        self.assertAlmostEqual(result.total, 145.0)

    def test_demand_charge_uses_maximum_measured_kva(self):
        tariff = TariffConfig(
            name="Demand", flat_energy_rate_per_kwh=1.0,
            demand_rate_per_kva=20.0,
        )
        result = calculate_bill(
            [self.interval(8, 5, kva=90), self.interval(9, 5, kva=110)],
            tariff,
        )
        self.assertAlmostEqual(result.demand_kva, 110.0)
        self.assertAlmostEqual(result.demand_charge, 2200.0)
        self.assertAlmostEqual(result.total, 2210.0)

    def test_kva_can_be_estimated_from_kw_and_power_factor(self):
        tariff = TariffConfig(
            name="Demand", flat_energy_rate_per_kwh=0.0,
            demand_rate_per_kva=10.0,
        )
        result = calculate_bill(
            [self.interval(8, 0, kw=88.0, pf=0.88)], tariff
        )
        self.assertAlmostEqual(result.demand_kva, 100.0)
        self.assertAlmostEqual(result.demand_charge, 1000.0)

    def test_demand_charge_requires_kva_or_kw_and_pf(self):
        tariff = TariffConfig(
            name="Demand", flat_energy_rate_per_kwh=1.0,
            demand_rate_per_kva=5.0,
        )
        with self.assertRaisesRegex(ValueError, "requires measured kVA"):
            calculate_bill([self.interval(8, 1)], tariff)

    def test_documented_per_kwh_levy(self):
        tariff = TariffConfig(
            name="Levy", flat_energy_rate_per_kwh=2.0,
            levies=(Levy("Environmental levy", "per_kwh", 0.10),),
        )
        result = calculate_bill([self.interval(8, 50)], tariff)
        self.assertAlmostEqual(result.energy_charge, 100.0)
        self.assertAlmostEqual(result.levy_total, 5.0)
        self.assertAlmostEqual(result.total, 105.0)

    def test_percentage_levy_applies_to_energy_charge(self):
        tariff = TariffConfig(
            name="Levy", flat_energy_rate_per_kwh=2.0,
            levies=(Levy("Documented percentage levy", "percentage_of_energy_charge", 0.05),),
        )
        result = calculate_bill([self.interval(8, 50)], tariff)
        self.assertAlmostEqual(result.levy_total, 5.0)
        self.assertAlmostEqual(result.total, 105.0)

    def test_time_of_use_bands_calculate_separate_energy_costs(self):
        tariff = TariffConfig(
            name="Illustrative TOU",
            time_bands=(
                TimeBand("off_peak", 0, 6, 1.0),
                TimeBand("day", 6, 18, 2.0),
                TimeBand("evening", 18, 24, 3.0),
            ),
        )
        result = calculate_bill(
            [self.interval(5, 10), self.interval(12, 10), self.interval(20, 10)],
            tariff,
        )
        self.assertEqual(result.energy_by_band_kwh, {
            "off_peak": 10.0, "day": 10.0, "evening": 10.0
        })
        self.assertAlmostEqual(result.energy_charge, 60.0)

    def test_incomplete_time_band_schedule_is_rejected_at_configuration(self):
        with self.assertRaisesRegex(ValueError, "cover the complete local day"):
            TariffConfig(
                name="Incomplete bands",
                time_bands=(TimeBand("day", 8, 18, 2.0),),
            )

    def test_time_band_gap_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "without gaps"):
            TariffConfig(
                name="Gapped bands",
                time_bands=(
                    TimeBand("night", 0, 6, 1.0),
                    TimeBand("day", 7, 24, 2.0),
                ),
            )

    def test_duplicate_interval_timestamps_are_rejected(self):
        tariff = TariffConfig(name="Flat", flat_energy_rate_per_kwh=1.0)
        duplicate = self.interval(8, 2)
        with self.assertRaisesRegex(ValueError, "duplicate timestamps"):
            calculate_bill([duplicate, duplicate], tariff)

    def test_out_of_order_intervals_are_rejected(self):
        tariff = TariffConfig(name="Flat", flat_energy_rate_per_kwh=1.0)
        with self.assertRaisesRegex(ValueError, "chronological order"):
            calculate_bill(
                [self.interval(9, 2), self.interval(8, 2)], tariff
            )

    def test_naive_timestamp_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "include a timezone"):
            LoadInterval(datetime(2026, 8, 1, 8), 1.0)

    def test_invalid_overlapping_time_bands_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "must not overlap"):
            TariffConfig(
                name="Overlap",
                time_bands=(
                    TimeBand("A", 0, 12, 1.0),
                    TimeBand("B", 11, 24, 2.0),
                ),
            )

    def test_whole_site_demand_charge_does_not_fall_if_other_load_sets_peak(self):
        tariff = TariffConfig(
            name="Whole-site example", flat_energy_rate_per_kwh=1.0,
            demand_rate_per_kva=10.0,
        )
        baseline = [
            self.interval(8, 100, kva=100),
            self.interval(9, 100, kva=80),
        ]
        vod = [
            self.interval(8, 100, kva=100),
            self.interval(9, 80, kva=60),
        ]
        comparison = compare_scenarios(baseline, vod, tariff)
        self.assertAlmostEqual(comparison.energy_saving_kwh, 20.0)
        self.assertAlmostEqual(comparison.demand_reduction_kva, 0.0)
        self.assertAlmostEqual(comparison.bill_saving, 20.0)

    def test_scenario_comparison_rejects_duplicate_timestamps(self):
        tariff = TariffConfig(
            name="Whole-site", flat_energy_rate_per_kwh=1.0,
            demand_rate_per_kva=5.0,
        )
        duplicate = self.interval(8, 2, kva=10)
        with self.assertRaisesRegex(ValueError, "duplicate timestamps"):
            compare_scenarios([duplicate, duplicate], [duplicate, duplicate], tariff)

    def test_verified_billed_demand_override_can_be_used(self):
        tariff = TariffConfig(
            name="Invoice comparison", flat_energy_rate_per_kwh=1.0,
            demand_rate_per_kva=10.0,
        )
        result = calculate_bill(
            [self.interval(8, 1, kva=90)],
            tariff,
            billed_demand_kva_override=120.0,
        )
        self.assertAlmostEqual(result.demand_kva, 120.0)
        self.assertAlmostEqual(result.demand_charge, 1200.0)

    def test_empty_billing_period_is_rejected(self):
        tariff = TariffConfig(name="Flat", flat_energy_rate_per_kwh=1.0)
        with self.assertRaisesRegex(ValueError, "At least one"):
            calculate_bill([], tariff)


if __name__ == "__main__":
    unittest.main()
