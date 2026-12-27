import unittest
from projects.thermal_box.icebox_physical_model import (
    IceBoxParameters, churchill_chu_cube_h, cube_area_m2,
    ice_side_resistance_k_w, predict_melting_time,
)

class IceBoxPhysicalModelTests(unittest.TestCase):
    def setUp(self):
        self.params = IceBoxParameters()

    def test_cube_area(self):
        self.assertAlmostEqual(cube_area_m2(0.05), 0.015)

    def test_report_initial_convection_and_resistance(self):
        self.assertAlmostEqual(churchill_chu_cube_h(self.params, 0.05), 5.36, delta=0.08)
        self.assertAlmostEqual(ice_side_resistance_k_w(self.params, 0.05), 7.22, delta=0.08)

    def test_cube_helpers_reject_boolean_and_non_numeric_edges(self):
        for edge in (True, "0.05"):
            with self.subTest(edge=edge), self.assertRaises(ValueError):
                cube_area_m2(edge)
            with self.subTest(edge=edge), self.assertRaises(ValueError):
                churchill_chu_cube_h(self.params, edge)

    def test_cube_area_rejects_overflowing_geometry(self):
        with self.assertRaises(ValueError):
            cube_area_m2(1e200)

    def test_convection_rejects_unrepresentable_geometry(self):
        with self.assertRaises(ValueError):
            churchill_chu_cube_h(self.params, 1e200)

    def test_initial_heat_flow_matches_report(self):
        result = predict_melting_time(self.params)
        self.assertAlmostEqual(result.initial_total_resistance_k_w, 9.37, delta=0.10)
        self.assertAlmostEqual(result.initial_heat_flow_w, 2.13, delta=0.03)

    def test_base_case_duration_is_near_report_prediction(self):
        result = predict_melting_time(self.params)
        self.assertAlmostEqual(result.total_time_s / 3600.0, 10.0, delta=0.15)

    def test_warmer_room_shortens_melting_time(self):
        cold = predict_melting_time(IceBoxParameters(ambient_temp_c=18.0))
        warm = predict_melting_time(IceBoxParameters(ambient_temp_c=24.0))
        self.assertGreater(cold.total_time_s, warm.total_time_s)

    def test_invalid_geometry_rejected(self):
        with self.assertRaises(ValueError):
            predict_melting_time(IceBoxParameters(end_probe_edge_m=0.05))

    def test_mass_must_match_cube_geometry(self):
        with self.assertRaises(ValueError):
            predict_melting_time(IceBoxParameters(ice_mass_kg=0.20))

    def test_boolean_and_non_numeric_parameters_are_rejected(self):
        for params in (
            IceBoxParameters(ambient_temp_c=True),
            IceBoxParameters(ice_mass_kg="0.1146"),
        ):
            with self.subTest(params=params), self.assertRaises(ValueError):
                predict_melting_time(params)

    def test_boolean_integration_step_count_is_rejected(self):
        with self.assertRaises(ValueError):
            predict_melting_time(self.params, steps=True)

if __name__ == "__main__":
    unittest.main()
