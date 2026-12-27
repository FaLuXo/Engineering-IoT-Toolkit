import unittest
from math import inf, nan

from projects.structural_beam.beam_calculator import analyze_udl
from projects.thermal_box.thermal_model import internal_temperature_c
from projects.construction_estimator.slab_estimator import estimate_slab


class TestStructuralBeam(unittest.TestCase):
    def test_simply_supported_beam_under_udl(self):
        result = analyze_udl(4.0, 2_000.0, 210e9, 8e-6)
        self.assertAlmostEqual(result.left_reaction_n, 4_000.0)
        self.assertAlmostEqual(result.right_reaction_n, 4_000.0)
        self.assertAlmostEqual(result.max_moment_nm, 4_000.0)
        self.assertAlmostEqual(
            result.max_deflection_m,
            5 * 2_000 * 4**4 / (384 * 210e9 * 8e-6),
        )

    def test_zero_load_gives_zero_response(self):
        result = analyze_udl(4, 0, 210e9, 8e-6)
        self.assertEqual(result.left_reaction_n, 0)
        self.assertEqual(result.max_moment_nm, 0)
        self.assertEqual(result.max_deflection_m, 0)

    def test_invalid_span(self):
        with self.assertRaises(ValueError):
            analyze_udl(0, 1_000, 200e9, 1e-5)

    def test_non_finite_beam_input(self):
        for value in (nan, inf, -inf):
            with self.subTest(value=value), self.assertRaises(ValueError):
                analyze_udl(value, 1_000, 200e9, 1e-5)


class TestThermalBox(unittest.TestCase):
    def test_initial_temperature(self):
        self.assertAlmostEqual(internal_temperature_c(0, 5, 20, 1.2, 0.25, 8_000), 5)

    def test_temperature_moves_towards_ambient(self):
        value = internal_temperature_c(3_600, 5, 20, 1.2, 0.25, 8_000)
        self.assertGreater(value, 5)
        self.assertLess(value, 20)

    def test_long_time_approaches_ambient(self):
        value = internal_temperature_c(1e9, 5, 20, 1.2, 0.25, 8_000)
        self.assertAlmostEqual(value, 20)

    def test_invalid_capacity(self):
        with self.assertRaises(ValueError):
            internal_temperature_c(10, 5, 20, 1.2, 0.25, 0)


class TestSlabEstimator(unittest.TestCase):
    def test_volume_and_cost(self):
        result = estimate_slab(8, 5, 0.15, 125, waste_fraction=0.05)
        self.assertAlmostEqual(result.net_volume_m3, 6.0)
        self.assertAlmostEqual(result.order_volume_m3, 6.3)
        self.assertAlmostEqual(result.material_cost, 787.5)

    def test_invalid_waste_fraction(self):
        with self.assertRaises(ValueError):
            estimate_slab(8, 5, 0.15, 125, waste_fraction=1.5)


if __name__ == "__main__":
    unittest.main()
