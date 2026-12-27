"""Analytical reference tests for the simply supported beam calculator."""
import unittest

from projects.structural_beam.beam_calculator import analyze_udl


class TestSimplySupportedBeam(unittest.TestCase):
    def test_full_span_udl_reference_case(self):
        result = analyze_udl(4.0, 2000.0, 210e9, 8.0e-6)
        self.assertAlmostEqual(result.left_reaction_n, 4000.0)
        self.assertAlmostEqual(result.right_reaction_n, 4000.0)
        self.assertAlmostEqual(result.max_moment_nm, 4000.0)
        self.assertAlmostEqual(result.max_deflection_m, 0.000992063492063492)

    def test_zero_udl_has_zero_response(self):
        result = analyze_udl(4.0, 0.0, 210e9, 8.0e-6)
        self.assertEqual(result.left_reaction_n, 0.0)
        self.assertEqual(result.max_moment_nm, 0.0)
        self.assertEqual(result.max_deflection_m, 0.0)

    def test_rejects_invalid_inputs(self):
        for args in (
            (0.0, 1000.0, 200e9, 1e-5),
            (4.0, -1.0, 200e9, 1e-5),
            (4.0, 1000.0, 0.0, 1e-5),
            (4.0, 1000.0, 200e9, 0.0),
            (float("nan"), 1000.0, 200e9, 1e-5),
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                analyze_udl(*args)


if __name__ == "__main__":
    unittest.main()
