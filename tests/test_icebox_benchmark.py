import unittest
from math import nan

from projects.thermal_box.icebox_benchmark import (
    HOURLY_BENCHMARK, HourlyBenchmark, benchmark_summary, remaining_time_metrics,
)


class TestIceBoxReportBenchmark(unittest.TestCase):
    def test_reported_conditions(self):
        summary = benchmark_summary()
        self.assertEqual(summary["ice_mass_g"], 114.6)
        self.assertEqual(summary["initial_ice_temperature_c"], -0.2)
        self.assertEqual(summary["mean_room_temperature_c"], 23.8)
        self.assertEqual(summary["reported_test_duration_min"], 470.0)
        self.assertEqual(summary["reported_model_rerun_duration_min"], 485.0)
        self.assertEqual(summary["reported_final_correction_k"], 0.96)

    def test_hourly_remaining_time_metrics(self):
        metrics = remaining_time_metrics()
        self.assertAlmostEqual(metrics["mae_min"], 7.25)
        self.assertAlmostEqual(metrics["rmse_min"], (506 / 8) ** 0.5)
        self.assertAlmostEqual(metrics["bias_min"], -2.0)

    def test_hourly_rows_and_fraction_bounds(self):
        self.assertEqual(len(HOURLY_BENCHMARK), 8)
        self.assertIsNone(HOURLY_BENCHMARK[0].water_melted_fraction)
        for row in HOURLY_BENCHMARK:
            self.assertGreaterEqual(row.board_melted_fraction, 0)
            self.assertLessEqual(row.board_melted_fraction, 1)
            if row.water_melted_fraction is not None:
                self.assertGreaterEqual(row.water_melted_fraction, 0)
                self.assertLessEqual(row.water_melted_fraction, 1)

    def test_custom_empty_benchmark_rejected(self):
        with self.assertRaises(ValueError):
            remaining_time_metrics(())

    def test_invalid_rows_and_non_finite_values_rejected(self):
        invalid = (
            (object(),),
            (HourlyBenchmark(0, nan, 470, 0, None, 1),),
            (HourlyBenchmark(0, 10, 9, 1.1, None, 1),),
            (HourlyBenchmark(-1, 10, 9, 0.5, None, 1),),
            (HourlyBenchmark(0, 10, 9, 0.5, 0.2, 0),),
        )
        for rows in invalid:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                remaining_time_metrics(rows)

    def test_unrepresentable_metric_rejected(self):
        rows = (HourlyBenchmark(0, 1e308, 0, 0, None, 1),)
        with self.assertRaises(ValueError):
            remaining_time_metrics(rows)


if __name__ == "__main__":
    unittest.main()
