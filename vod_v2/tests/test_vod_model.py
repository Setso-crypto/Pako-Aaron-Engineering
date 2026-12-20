import math
import unittest
from vod_model import Fan, Finance, Tariff, default_fans, evaluate

class VoDModelTests(unittest.TestCase):
    def test_100_percent_flow_is_rated_power(self):
        fan = Fan("Test", rated_electrical_kw=75, low_flow_ratio=1.0,
                  minimum_required_flow_ratio=0.4)
        self.assertAlmostEqual(fan.electrical_power_kw(1.0), 75.0)

    def test_zero_low_flow_hours_means_no_energy_saving(self):
        fans = default_fans()
        for f in fans:
            f.low_start_hour = 0; f.low_end_hour = 1
            f.low_flow_ratio = 1.0
        r = evaluate(fans=fans)
        self.assertAlmostEqual(r["daily_energy_saving_bwp"], 0.0, places=8)
        self.assertAlmostEqual(r["energy_reduction_fraction"], 0.0, places=8)

    def test_minimum_flow_floor_is_respected(self):
        f = Fan("F1", low_flow_ratio=0.30, minimum_required_flow_ratio=0.60)
        self.assertAlmostEqual(f.scheduled_flow(0, set()), 0.60)

    def test_demand_profile_floor_is_respected(self):
        profile = [0.8] * 24
        f = Fan("F1", low_flow_ratio=0.45, minimum_required_flow_ratio=0.4,
                demand_profile=profile)
        self.assertAlmostEqual(f.scheduled_flow(0, set()), 0.8)

    def test_forced_full_flow_overrides_schedule(self):
        f = Fan("F1", low_flow_ratio=0.45)
        self.assertEqual(f.scheduled_flow(2, {2}), 1.0)

    def test_full_flow_override_removes_saving_for_single_fan_day(self):
        f = Fan("F1", low_flow_ratio=0.45)
        r = evaluate([f], forced_full_flow_hours=range(24))
        self.assertAlmostEqual(r["daily_energy_saving_bwp"], 0.0, places=8)

    def test_invalid_schedule_is_rejected(self):
        f = Fan("F1", low_start_hour=8, low_end_hour=6)
        with self.assertRaises(ValueError):
            evaluate([f])

    def test_no_demand_charge_saving_when_peak_unchanged(self):
        r = evaluate(tariff=Tariff(demand_bwp_per_kva_month=210.0))
        self.assertAlmostEqual(r["monthly_demand_saving_bwp"], 0.0, places=8)

    def test_npv_matches_manual_cashflow(self):
        f = Finance(capex_bwp=1000, annual_maintenance_bwp=0,
                    discount_rate=0.10, project_life_years=2,
                    operating_days_per_year=0)
        r = evaluate([Fan("F1", low_flow_ratio=1.0)], finance=f)
        self.assertAlmostEqual(r["npv_bwp"], -1000.0)

if __name__ == "__main__":
    unittest.main()
