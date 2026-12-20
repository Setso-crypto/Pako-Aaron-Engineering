import unittest
from ventilation_network import Airway, NetworkNode, solve_network


class VentilationNetworkTests(unittest.TestCase):
    def test_single_airway(self):
        r = solve_network([NetworkNode("in", 100), NetworkNode("out", 0)],
                          [Airway("A", "in", "out", 100)])
        self.assertAlmostEqual(r["airways"]["A"]["airflow_m3_s"], 1.0)

    def test_parallel_branches(self):
        r = solve_network([NetworkNode("in", 100), NetworkNode("out", 0)], [
            Airway("A", "in", "out", 100), Airway("B", "in", "out", 400)])
        self.assertAlmostEqual(r["airways"]["A"]["airflow_m3_s"], 1.0)
        self.assertAlmostEqual(r["airways"]["B"]["airflow_m3_s"], 0.5)

    def test_series_branches_balance_and_solve_pressure(self):
        r = solve_network([NetworkNode("in", 100), NetworkNode("j"), NetworkNode("out", 0)], [
            Airway("A", "in", "j", 100), Airway("B", "j", "out", 300)])
        self.assertAlmostEqual(r["airways"]["A"]["airflow_m3_s"], 0.5, places=7)
        self.assertAlmostEqual(r["airways"]["B"]["airflow_m3_s"], 0.5, places=7)
        self.assertAlmostEqual(r["node_pressures_pa"]["j"], 75.0, places=6)

    def test_split_and_recombine_mass_conservation(self):
        r = solve_network([
            NetworkNode("in", 100), NetworkNode("split"), NetworkNode("out", 0)], [
            Airway("inlet", "in", "split", 25),
            Airway("b1", "split", "out", 100), Airway("b2", "split", "out", 100)])
        q_in = r["airways"]["inlet"]["airflow_m3_s"]
        q_out = r["airways"]["b1"]["airflow_m3_s"] + r["airways"]["b2"]["airflow_m3_s"]
        self.assertAlmostEqual(q_in, q_out, places=7)
        self.assertAlmostEqual(r["maximum_junction_imbalance_m3_s"], 0.0, places=7)

    def test_constant_pressure_fan_boost(self):
        r = solve_network([NetworkNode("in", 0), NetworkNode("out", 0)],
                          [Airway("fan", "in", "out", 100, fan_pressure_rise_pa=100)])
        self.assertAlmostEqual(r["airways"]["fan"]["airflow_m3_s"], 1.0)

    def test_reverse_flow_direction(self):
        r = solve_network([NetworkNode("a", 0), NetworkNode("b", 100)],
                          [Airway("A", "a", "b", 100)])
        self.assertAlmostEqual(r["airways"]["A"]["airflow_m3_s"], -1.0)
        self.assertEqual(r["airways"]["A"]["direction"], "b -> a")

    def test_minimum_airflow_is_reported(self):
        r = solve_network([NetworkNode("a", 100), NetworkNode("b", 0)],
                          [Airway("A", "a", "b", 100, minimum_airflow_m3_s=1.2)])
        self.assertFalse(r["airways"]["A"]["meets_minimum_airflow"])

    def test_missing_boundary_rejected(self):
        with self.assertRaises(ValueError):
            solve_network([NetworkNode("a"), NetworkNode("b")], [Airway("A", "a", "b", 10)])

    def test_missing_endpoint_rejected(self):
        with self.assertRaises(ValueError):
            solve_network([NetworkNode("a", 10)], [Airway("A", "a", "missing", 10)])

    def test_disconnected_component_without_boundary_rejected(self):
        with self.assertRaises(ValueError):
            solve_network([NetworkNode("a", 10), NetworkNode("b", 0),
                           NetworkNode("c"), NetworkNode("d")], [
                Airway("A", "a", "b", 10), Airway("B", "c", "d", 10)])

    def test_non_positive_resistance_rejected(self):
        with self.assertRaises(ValueError):
            solve_network([NetworkNode("a", 10), NetworkNode("b", 0)],
                          [Airway("A", "a", "b", 0)])

    def test_measured_fan_curve_coupled_to_network_branch(self):
        from fan_performance import FanCurve
        curve = FanCurve(
            points=((1.0, 1000.0, 2.0), (3.0, 500.0, 3.0)),
            reference_speed_rpm=1500.0,
        )
        result = solve_network(
            [NetworkNode("in", 0.0), NetworkNode("out", 0.0)],
            [Airway("main-fan", "in", "out", 500.0, fan_curve=curve)],
        )
        fan = result["airways"]["main-fan"]
        self.assertGreater(fan["airflow_m3_s"], 1.0)
        self.assertLess(fan["airflow_m3_s"], 3.0)
        self.assertAlmostEqual(
            fan["fan_pressure_rise_pa"],
            fan["frictional_pressure_loss_pa"],
            places=6,
        )
        self.assertGreater(fan["fan_electrical_input_kw"], 0.0)
        self.assertAlmostEqual(
            result["total_fan_electrical_input_kw"],
            fan["fan_electrical_input_kw"],
        )

    def test_measured_fan_curve_speed_scaling(self):
        from fan_performance import FanCurve
        curve = FanCurve(
            points=((1.0, 1000.0, 2.0), (3.0, 500.0, 3.0)),
            reference_speed_rpm=1500.0,
        )
        result = solve_network(
            [NetworkNode("in", 0.0), NetworkNode("out", 0.0)],
            [Airway("aux-fan", "in", "out", 500.0,
                    fan_curve=curve, fan_speed_ratio=0.5)],
        )
        fan = result["airways"]["aux-fan"]
        self.assertEqual(fan["fan_speed_ratio"], 0.5)
        self.assertLess(fan["airflow_m3_s"], 1.5)

    def test_rejects_fan_curve_extrapolation(self):
        from fan_performance import FanCurve
        curve = FanCurve(
            points=((1.0, 1000.0, 2.0), (3.0, 500.0, 3.0)),
            reference_speed_rpm=1500.0,
        )
        with self.assertRaises(ValueError):
            solve_network(
                [NetworkNode("in", 0.0), NetworkNode("out", 0.0)],
                [Airway("fan", "in", "out", 1.0, fan_curve=curve)],
            )

    def test_rejects_simultaneous_constant_and_measured_fan(self):
        from fan_performance import FanCurve
        curve = FanCurve(
            points=((1.0, 1000.0, 2.0), (3.0, 500.0, 3.0)),
            reference_speed_rpm=1500.0,
        )
        with self.assertRaises(ValueError):
            solve_network(
                [NetworkNode("in", 0.0), NetworkNode("out", 0.0)],
                [Airway("fan", "in", "out", 500.0,
                        fan_pressure_rise_pa=100.0, fan_curve=curve)],
            )

    def test_measured_fan_curve_with_unknown_junction(self):
        from fan_performance import FanCurve
        curve = FanCurve(
            points=((0.5, 1000.0, 1.0), (3.0, 500.0, 3.0)),
            reference_speed_rpm=1500.0,
        )
        result = solve_network(
            [
                NetworkNode("intake", 0.0),
                NetworkNode("junction"),
                NetworkNode("return", 0.0),
            ],
            [
                Airway("fan", "intake", "junction", 200.0, fan_curve=curve),
                Airway("outlet", "junction", "return", 500.0),
            ],
        )
        fan_flow = result["airways"]["fan"]["airflow_m3_s"]
        outlet_flow = result["airways"]["outlet"]["airflow_m3_s"]
        self.assertGreater(fan_flow, 0.5)
        self.assertLess(fan_flow, 3.0)
        self.assertAlmostEqual(fan_flow, outlet_flow, places=7)
        self.assertAlmostEqual(
            result["maximum_junction_imbalance_m3_s"], 0.0, places=7
        )


if __name__ == "__main__":
    unittest.main()
