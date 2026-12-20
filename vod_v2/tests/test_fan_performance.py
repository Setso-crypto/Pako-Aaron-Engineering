import csv
import math
import tempfile
import unittest
from pathlib import Path

from fan_performance import FanCurve, load_fan_curve_csv


class FanPerformanceTests(unittest.TestCase):
    def setUp(self):
        # Two measured points at a common reference speed. Both imply 50%
        # wire-to-air efficiency from Q*static pressure / electrical input.
        self.curve = FanCurve(
            points=((1.0, 1000.0, 2.0), (3.0, 500.0, 3.0)),
            reference_speed_rpm=1500.0,
        )

    def test_solves_intersection_with_quadratic_system_curve(self):
        result = self.curve.operating_point(system_resistance_pa_s2_per_m6=200.0)
        self.assertAlmostEqual(
            result["fan_static_pressure_pa"],
            result["system_pressure_pa"],
            places=6,
        )
        self.assertGreater(result["airflow_m3_s"], 1.0)
        self.assertLess(result["airflow_m3_s"], 3.0)
        self.assertAlmostEqual(result["wire_to_air_efficiency"], 0.5, places=6)

    def test_electrical_input_uses_air_power_and_measured_efficiency(self):
        result = self.curve.operating_point(system_resistance_pa_s2_per_m6=200.0)
        expected = (
            result["airflow_m3_s"] * result["fan_static_pressure_pa"]
            / (1000.0 * result["wire_to_air_efficiency"])
        )
        self.assertAlmostEqual(result["electrical_input_kw"], expected, places=9)

    def test_speed_scaling_applies_affinity_laws(self):
        result = self.curve.operating_point(
            system_resistance_pa_s2_per_m6=100.0, speed_ratio=0.5
        )
        self.assertAlmostEqual(result["speed_ratio"], 0.5)
        self.assertLess(result["airflow_m3_s"], 1.5)
        self.assertLess(result["fan_static_pressure_pa"], 250.0 + 1e-6)
        self.assertAlmostEqual(
            result["fan_static_pressure_pa"], result["system_pressure_pa"], places=6
        )

    def test_rejects_unbracketed_operating_point(self):
        with self.assertRaises(ValueError):
            self.curve.operating_point(system_resistance_pa_s2_per_m6=1.0)

    def test_rejects_efficiency_above_one(self):
        with self.assertRaises(ValueError):
            FanCurve(
                points=((1.0, 1000.0, 0.5), (3.0, 500.0, 1.0)),
                reference_speed_rpm=1500.0,
            )

    def test_rejects_non_monotonic_fan_curve(self):
        with self.assertRaises(ValueError):
            FanCurve(
                points=((1.0, 500.0, 1.0), (3.0, 1000.0, 3.0)),
                reference_speed_rpm=1500.0,
            )

    def test_loads_points_from_site_template_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "measurements.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=[
                        "fan_id", "airflow_m3_s", "static_pressure_pa",
                        "measured_electrical_kw", "fan_speed_rpm",
                    ],
                )
                writer.writeheader()
                writer.writerow({
                    "fan_id": "AUX-01", "airflow_m3_s": 1,
                    "static_pressure_pa": 1000, "measured_electrical_kw": 2,
                    "fan_speed_rpm": 1500,
                })
                writer.writerow({
                    "fan_id": "AUX-01", "airflow_m3_s": 3,
                    "static_pressure_pa": 500, "measured_electrical_kw": 3,
                    "fan_speed_rpm": 1500,
                })
            loaded = load_fan_curve_csv(path, "AUX-01")
            self.assertEqual(len(loaded.points), 2)
            self.assertAlmostEqual(loaded.reference_speed_rpm, 1500)

    def test_rejects_mixed_reference_speeds(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "measurements.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=[
                        "fan_id", "airflow_m3_s", "static_pressure_pa",
                        "measured_electrical_kw", "fan_speed_rpm",
                    ],
                )
                writer.writeheader()
                writer.writerow({
                    "fan_id": "AUX-01", "airflow_m3_s": 1,
                    "static_pressure_pa": 1000, "measured_electrical_kw": 2,
                    "fan_speed_rpm": 1500,
                })
                writer.writerow({
                    "fan_id": "AUX-01", "airflow_m3_s": 3,
                    "static_pressure_pa": 500, "measured_electrical_kw": 3,
                    "fan_speed_rpm": 1200,
                })
            with self.assertRaises(ValueError):
                load_fan_curve_csv(path, "AUX-01")


if __name__ == "__main__":
    unittest.main()
