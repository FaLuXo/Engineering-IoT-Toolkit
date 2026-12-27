"""Tests for the Ice Box visualization data preparation."""
import unittest

from projects.thermal_box.icebox_physical_model import IceBoxParameters, simulate_melting
from projects.thermal_box.visualize_icebox import build_benchmark_comparison


class IceBoxVisualizationTests(unittest.TestCase):
    def test_report_comparison_has_all_eight_hourly_rows(self):
        params = IceBoxParameters(ambient_temp_c=23.8, initial_ice_temp_c=-0.2)
        trajectory = simulate_melting(params, sample_interval_s=600, integration_step_s=5)
        rows, metrics = build_benchmark_comparison(trajectory)

        self.assertEqual(len(rows), 8)
        self.assertEqual(rows[0]["elapsed_hour"], 0)
        self.assertEqual(rows[-1]["elapsed_hour"], 7)
        self.assertTrue(all(value >= 0 for value in (
            metrics["mae_min"], metrics["rmse_min"]
        )))
        self.assertIn("bias_min", metrics)

    def test_comparison_preserves_report_remaining_time_values(self):
        params = IceBoxParameters(ambient_temp_c=23.8, initial_ice_temp_c=-0.2)
        trajectory = simulate_melting(params, sample_interval_s=600, integration_step_s=5)
        rows, _ = build_benchmark_comparison(trajectory)

        self.assertEqual(rows[0]["report_remaining_min"], 470)
        self.assertEqual(rows[-1]["report_remaining_min"], 50)


if __name__ == "__main__":
    unittest.main()
