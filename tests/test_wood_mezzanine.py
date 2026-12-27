import unittest

from projects.wood_mezzanine.mezzanine_joist import (
    analyze_joist, long_term_deflection, rectangular_section_properties,
    screen_joist_demands, JoistResult,
)


class TestMezzanineJoist(unittest.TestCase):
    def test_udl_and_center_point_load(self):
        result = analyze_joist(
            4.0, 2.0, 0.5, 200e9, 0.1 * 0.2**3 / 12, 1_000,
            0.1 * 0.2**2 / 6,
            section_width_m=0.1, section_depth_m=0.2, bearing_length_m=0.05,
        )
        self.assertAlmostEqual(result.line_load_n_per_m, 1_000)
        self.assertAlmostEqual(result.left_reaction_n, 2_500)
        self.assertAlmostEqual(result.max_moment_nm, 3_000)
        self.assertAlmostEqual(result.max_bending_stress_pa, 4.5e6)
        self.assertAlmostEqual(result.max_shear_force_n, 2_500)
        self.assertAlmostEqual(result.max_rectangular_shear_stress_pa, 187_500)
        self.assertAlmostEqual(result.support_bearing_stress_pa, 500_000)

    def test_no_point_load(self):
        result = analyze_joist(4, 2, 0.5, 200e9, 1e-5)
        self.assertAlmostEqual(result.left_reaction_n, 2_000)
        self.assertAlmostEqual(result.max_moment_nm, 2_000)
        self.assertIsNone(result.max_rectangular_shear_stress_pa)

    def test_rectangular_section_properties(self):
        inertia, modulus = rectangular_section_properties(0.070, 0.200)
        self.assertAlmostEqual(inertia, 4.6666666667e-5)
        self.assertAlmostEqual(modulus, 4.6666666667e-4)

    def test_reference_case(self):
        b, h = 0.070, 0.200
        inertia, modulus = rectangular_section_properties(b, h)
        result = analyze_joist(
            3.05, 300 * 9.81 / 1_000, 0.300, 11e9, inertia,
            section_modulus_m3=modulus, section_width_m=b,
            section_depth_m=h, bearing_length_m=0.070,
        )
        self.assertAlmostEqual(result.line_load_n_per_m, 882.9, places=6)
        self.assertAlmostEqual(result.left_reaction_n, 1346.4225, places=4)
        self.assertAlmostEqual(result.max_moment_nm, 1026.64715625, places=5)
        self.assertAlmostEqual(result.midspan_deflection_m * 1e3, 1.937984, places=5)
        self.assertAlmostEqual(result.max_bending_stress_pa / 1e6, 2.199958, places=5)
        self.assertAlmostEqual(result.max_rectangular_shear_stress_pa / 1e6, 0.14426, places=4)
        self.assertAlmostEqual(result.support_bearing_stress_pa / 1e6, 0.27478, places=4)


    def test_rejects_inconsistent_rectangular_section_properties(self):
        with self.assertRaises(ValueError):
            analyze_joist(
                3.05, 2.943, 0.3, 11e9, 1e-5,
                section_modulus_m3=4.6666666667e-4,
                section_width_m=0.07, section_depth_m=0.2,
                bearing_length_m=0.07,
            )
        inertia, _ = rectangular_section_properties(0.07, 0.2)
        with self.assertRaises(ValueError):
            analyze_joist(
                3.05, 2.943, 0.3, 11e9, inertia,
                section_modulus_m3=1e-3,
                section_width_m=0.07, section_depth_m=0.2,
                bearing_length_m=0.07,
            )

    def test_explicit_demand_capacity_screening(self):
        b, h = 0.070, 0.200
        inertia, modulus = rectangular_section_properties(b, h)
        result = analyze_joist(
            3.05, 300 * 9.81 / 1_000, 0.300, 11e9, inertia,
            section_modulus_m3=modulus, section_width_m=b,
            section_depth_m=h, bearing_length_m=0.070,
        )
        screening = screen_joist_demands(
            result, 5e6, 200e3, 300e3, 0.003
        )
        self.assertAlmostEqual(screening.bending_ratio, 2.199958 / 5, places=5)
        self.assertLess(screening.shear_ratio, 1.0)
        self.assertLess(screening.bearing_ratio, 1.0)
        self.assertLess(screening.deflection_ratio, 1.0)
        self.assertTrue(screening.all_limits_met)

    def test_screening_flags_exceeded_limit(self):
        b, h = 0.070, 0.200
        inertia, modulus = rectangular_section_properties(b, h)
        result = analyze_joist(
            3.05, 300 * 9.81 / 1_000, 0.300, 11e9, inertia,
            section_modulus_m3=modulus, section_width_m=b,
            section_depth_m=h, bearing_length_m=0.070,
        )
        screening = screen_joist_demands(
            result, 1e6, 100e3, 100e3, 0.001
        )
        self.assertFalse(screening.all_limits_met)
        self.assertGreater(screening.bending_ratio, 1.0)
        self.assertGreater(screening.deflection_ratio, 1.0)

    def test_screening_requires_complete_stress_results(self):
        result = analyze_joist(3.05, 2.943, 0.3, 11e9, 1e-5)
        with self.assertRaises(ValueError):
            screen_joist_demands(result, 5e6, 200e3, 300e3, 0.003)

    def test_screening_rejects_invalid_limits(self):
        b, h = 0.070, 0.200
        inertia, modulus = rectangular_section_properties(b, h)
        result = analyze_joist(
            3.05, 2.943, 0.300, 11e9, inertia,
            section_modulus_m3=modulus, section_width_m=b,
            section_depth_m=h, bearing_length_m=0.070,
        )
        with self.assertRaises(ValueError):
            screen_joist_demands(result, 0, 200e3, 300e3, 0.003)

    def test_screening_rejects_non_finite_or_negative_demands(self):
        invalid_results = (
            JoistResult(1, 1, 1, 1, float("nan"), 1, 1, 1, 1),
            JoistResult(1, 1, 1, 1, -0.001, 1, 1, 1, 1),
            JoistResult(1, 1, 1, 1, 0.001, float("inf"), 1, 1, 1),
            JoistResult(1, 1, 1, 1, 0.001, 1, 1, -1, 1),
        )
        for result in invalid_results:
            with self.subTest(result=result), self.assertRaises(ValueError):
                screen_joist_demands(result, 5e6, 200e3, 300e3, 0.003)

    def test_long_term_deflection(self):
        self.assertAlmostEqual(long_term_deflection(0.002, 0.001, 0.6, 0.3), 0.00438)

    def test_rejects_overflowing_joist_result(self):
        with self.assertRaises(ValueError):
            analyze_joist(1e308, 1e308, 1, 1e9, 1)


    def test_rejects_overflowing_section_properties(self):
        with self.assertRaises(ValueError):
            rectangular_section_properties(1e308, 1e308)

    def test_rejects_overflowing_long_term_deflection(self):
        with self.assertRaises(ValueError):
            long_term_deflection(1e308, 1e308, 1e308, 1.0)

    def test_rejects_overflowing_screening_ratio(self):
        result = JoistResult(1, 1, 1, 1, 1e308, 1e308, 1, 1e308, 1e308)
        with self.assertRaises(ValueError):
            screen_joist_demands(result, 1e-308, 1e-308, 1e-308, 1e-308)

    def test_invalid_inputs(self):
        for args in ((4, 2, 0, 200e9, 1e-5), (4, 2, 0.5, 200e9, 1e-5, -1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                analyze_joist(*args)
        with self.assertRaises(ValueError):
            analyze_joist(4, 2, 0.5, 200e9, 1e-5, section_width_m=0.1)
        with self.assertRaises(ValueError):
            rectangular_section_properties(0.07, 0)


if __name__ == "__main__":
    unittest.main()
