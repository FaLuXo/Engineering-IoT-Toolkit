import unittest
from projects.thermal_box.icebox_physical_model import (
    IceBoxParameters, predict_melting_time, simulate_melting,
)

class IceBoxTrajectoryTests(unittest.TestCase):
    def test_trajectory_starts_at_initial_condition_and_ends_at_probe_threshold(self):
        points = simulate_melting(IceBoxParameters(), sample_interval_s=600)
        self.assertLess(points[0].ice_temperature_c, 0.0)
        self.assertEqual(points[0].melted_fraction, 0.0)
        self.assertAlmostEqual(points[-1].melted_fraction, 1.0 - (0.007 / 0.05)**3)
        self.assertAlmostEqual(points[-1].cube_edge_m, 0.007, places=6)
        self.assertGreater(points[-1].elapsed_s, points[0].elapsed_s)

    def test_melt_fraction_is_monotonic(self):
        points = simulate_melting(IceBoxParameters(), sample_interval_s=300)
        fractions = [p.melted_fraction for p in points]
        self.assertEqual(fractions, sorted(fractions))

    def test_prediction_and_trajectory_agree_across_conditions(self):
        cases = (
            IceBoxParameters(),
            IceBoxParameters(ambient_temp_c=18.0, initial_ice_temp_c=-10.0),
            IceBoxParameters(ambient_temp_c=24.0, initial_ice_temp_c=-5.0),
            IceBoxParameters(ambient_temp_c=23.8, initial_ice_temp_c=-0.2),
        )
        for params in cases:
            with self.subTest(
                ambient_temp_c=params.ambient_temp_c,
                initial_ice_temp_c=params.initial_ice_temp_c,
            ):
                prediction = predict_melting_time(params)
                trajectory = simulate_melting(
                    params, sample_interval_s=900, integration_step_s=0.5
                )
                simulated_duration = trajectory[-1].elapsed_s
                relative_error = abs(
                    simulated_duration - prediction.total_time_s
                ) / prediction.total_time_s
                # The predictor uses the report's mean-driving-temperature
                # warm-up approximation; the trajectory integrates the heat
                # balance. A 2% envelope allows this known method difference.
                self.assertLess(relative_error, 0.02)

    def test_confirmation_period_is_included_without_more_melting(self):
        points = simulate_melting(IceBoxParameters(), sample_interval_s=300)
        threshold, confirmation = points[-2], points[-1]
        self.assertEqual(threshold.phase, "melting")
        self.assertEqual(confirmation.phase, "confirmation")
        self.assertAlmostEqual(
            confirmation.elapsed_s - threshold.elapsed_s, 180.0
        )
        self.assertEqual(confirmation.melted_fraction, threshold.melted_fraction)
        self.assertEqual(confirmation.heat_flow_w, 0.0)

    def test_zero_confirmation_time_does_not_add_duplicate_point(self):
        points = simulate_melting(
            IceBoxParameters(confirmation_time_s=0.0), sample_interval_s=300
        )
        self.assertNotEqual(points[-1].phase, "confirmation")

    def test_invalid_sampling_interval_rejected(self):
        with self.assertRaises(ValueError):
            simulate_melting(IceBoxParameters(), sample_interval_s=0)

    def test_invalid_natural_convection_properties_rejected(self):
        for params in (
            IceBoxParameters(air_beta_k_inv=0.0),
            IceBoxParameters(air_beta_k_inv=-1e-3),
            IceBoxParameters(convection_delta_t_k=0.0),
            IceBoxParameters(convection_delta_t_k=-2.0),
        ):
            with self.subTest(params=params), self.assertRaises(ValueError):
                simulate_melting(params)

    def test_trajectory_has_finite_nonnegative_heat_flow(self):
        points = simulate_melting(IceBoxParameters(), sample_interval_s=600)
        self.assertTrue(all(p.heat_flow_w >= 0 for p in points))
        self.assertTrue(all(
            p.heat_flow_w < float("inf") for p in points
        ))

if __name__ == "__main__":
    unittest.main()
