import unittest

from projects.thermal_box.icebox_benchmark import (
    HOURLY_BENCHMARK, benchmark_summary, remaining_time_metrics,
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
        for row in HOURLY_BENCHMARK:
            self.assertGreaterEqual(row.board_melted_fraction, 0)
            self.assertLessEqual(row.board_melted_fraction, 1)
            self.assertGreaterEqual(row.water_melted_fraction, 0) if row.elapsed_hour else None
            self.assertLessEqual(row.water_melted_fraction, 1) if row.elapsed_hour else None

    def test_custom_empty_benchmark_rejected(self):
        with self.assertRaises(ValueError):
            remaining_time_metrics(())


if __name__ == "__main__":
    unittest.main()
