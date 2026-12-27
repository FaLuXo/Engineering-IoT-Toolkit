import unittest
from math import nan

from projects.thermal_box.experimental_metrics import comparison_metrics


class TestThermalComparisonMetrics(unittest.TestCase):
    def test_exact_match(self):
        result = comparison_metrics([1, 2, 3], [1, 2, 3])
        self.assertEqual(result, {"mae_c": 0.0, "rmse_c": 0.0, "bias_c": 0.0})

    def test_known_errors(self):
        result = comparison_metrics([2, 4], [1, 2])
        self.assertAlmostEqual(result["mae_c"], 1.5)
        self.assertAlmostEqual(result["rmse_c"], (2.5) ** 0.5)
        self.assertAlmostEqual(result["bias_c"], 1.5)

    def test_mismatched_or_empty_series(self):
        for predicted, measured in (([], []), ([1], [1, 2])):
            with self.subTest(predicted=predicted), self.assertRaises(ValueError):
                comparison_metrics(predicted, measured)

    def test_non_finite_value(self):
        with self.assertRaises(ValueError):
            comparison_metrics([1, nan], [1, 2])

    def test_unrepresentable_metric_rejected(self):
        with self.assertRaises(ValueError):
            comparison_metrics([1e308, -1e308], [0, 0])

    def test_non_iterable_series_rejected(self):
        with self.assertRaises(ValueError):
            comparison_metrics(1, [1])


if __name__ == "__main__":
    unittest.main()
