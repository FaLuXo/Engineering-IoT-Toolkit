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
        self.assertAlmostEqual(result.max_deflection_m, 5 * 2_000 * 4**4 / (384 * 210e9 * 8e-6))

    def test_zero_load(self):
        self.assertEqual(analyze_udl(4, 0, 210e9, 8e-6).max_deflection_m, 0)

    def test_rejects_overflowing_beam_result(self):
        with self.assertRaises(ValueError):
            analyze_udl(1e308, 1e308, 1, 1)

    def test_invalid_values(self):
        for args in ((0, 1_000, 200e9, 1e-5), (4, -1, 200e9, 1e-5),
                     (4, 1_000, 200e9, 0), (nan, 1_000, 200e9, 1e-5)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                analyze_udl(*args)


class TestThermalBox(unittest.TestCase):
    def test_initial_temperature(self):
        self.assertAlmostEqual(internal_temperature_c(0, 5, 20, 1.2, 0.25, 8000), 5)

    def test_temperature_moves_towards_ambient(self):
        value = internal_temperature_c(3600, 5, 20, 1.2, 0.25, 8000)
        self.assertGreater(value, 5)
        self.assertLess(value, 20)

    def test_long_time_approaches_ambient(self):
        self.assertAlmostEqual(internal_temperature_c(1e9, 5, 20, 1.2, 0.25, 8000), 20)

    def test_rejects_overflowing_temperature_result(self):
        with self.assertRaises(ValueError):
            internal_temperature_c(0, 1e308, -1e308, 1, 1, 1)

    def test_invalid_inputs(self):
        for args in ((10, 5, 20, 1.2, 0.25, 0), (10, 5, 20, 1.2, 0.25, inf),
                     (-1, 5, 20, 1.2, 0.25, 8000)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                internal_temperature_c(*args)


class TestSlabEstimator(unittest.TestCase):
    def test_volume_and_cost(self):
        result = estimate_slab(8, 5, 0.15, 125, waste_fraction=0.05)
        self.assertAlmostEqual(result.net_volume_m3, 6.0)
        self.assertAlmostEqual(result.order_volume_m3, 6.3)
        self.assertAlmostEqual(result.material_cost, 787.5)

    def test_rejects_overflowing_estimate(self):
        with self.assertRaises(ValueError):
            estimate_slab(1e308, 1e308, 1, 100)

    def test_invalid_values(self):
        for args in ((8, 5, 0.15, 125, 1.5), (8, 5, 0.15, -1, 0),
                     (8, 5, 0.15, inf, 0), (8, 5, 0.15, 125, nan)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                estimate_slab(*args)


if __name__ == "__main__":
    unittest.main()
