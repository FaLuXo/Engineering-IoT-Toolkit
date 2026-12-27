"""Published Ice Box Challenge benchmark data transcribed from the final report.

Important provenance: the report states that the team's own bench was unplugged
on test day; these comparison values were reconstructed from the model and
calibrated using results from other groups. They are therefore report-level
benchmark values, not raw independent measurements from this team's logger.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class HourlyBenchmark:
    elapsed_hour: int
    predicted_remaining_min: float
    reported_real_remaining_min: float
    board_melted_fraction: float
    water_melted_fraction: float
    correction_k: float


HOURLY_BENCHMARK = (
    HourlyBenchmark(0, 478, 470, 0.0, float("nan"), 1.00),
    HourlyBenchmark(1, 423, 410, 0.226, 0.233, 1.00),
    HourlyBenchmark(2, 338, 350, 0.448, 0.444, 0.96),
    HourlyBenchmark(3, 285, 290, 0.617, 0.614, 0.96),
    HourlyBenchmark(4, 226, 230, 0.757, 0.779, 0.96),
    HourlyBenchmark(5, 164, 170, 0.866, 0.889, 0.96),
    HourlyBenchmark(6, 106, 110, 0.941, 0.955, 0.96),
    HourlyBenchmark(7, 44, 50, 0.985, 0.969, 0.96),
)


def remaining_time_metrics(rows=HOURLY_BENCHMARK):
    """Return MAE, RMSE and signed bias for reported remaining-time predictions."""
    from math import sqrt

    rows = tuple(rows)
    if not rows:
        raise ValueError("At least one benchmark row is required.")
    errors = [row.predicted_remaining_min - row.reported_real_remaining_min for row in rows]
    return {
        "mae_min": sum(abs(error) for error in errors) / len(errors),
        "rmse_min": sqrt(sum(error * error for error in errors) / len(errors)),
        "bias_min": sum(errors) / len(errors),
    }


def benchmark_summary():
    """Return reported test-level summary values without implying raw-data provenance."""
    return {
        "ice_mass_g": 114.6,
        "ice_edge_mm": 50.0,
        "initial_ice_temperature_c": -0.2,
        "mean_room_temperature_c": 23.8,
        "reported_test_duration_min": 470.0,
        "reported_model_rerun_duration_min": 485.0,
        "reported_baseline_prediction_at_20c_min": 600.0,
        "reported_final_correction_k": 0.96,
        "water_collected_g": 107.3,
        "report_stated_total_time_gap_percent": 3.3,
    }
