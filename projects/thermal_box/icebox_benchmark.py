"""Published Ice Box Challenge benchmark data transcribed from the final report.

Important provenance: the report states that the team's own bench was unplugged
on test day; these comparison values were reconstructed from the model and
calibrated using results from other groups. They are therefore report-level
benchmark values, not raw independent measurements from this team's logger.
"""
from dataclasses import dataclass
from math import isfinite, sqrt
from numbers import Integral

from engineering_iot._validation import require_finite_number


@dataclass(frozen=True)
class HourlyBenchmark:
    elapsed_hour: int
    predicted_remaining_min: float
    reported_real_remaining_min: float
    board_melted_fraction: float
    water_melted_fraction: float | None
    correction_k: float


HOURLY_BENCHMARK = (
    HourlyBenchmark(0, 478, 470, 0.0, None, 1.00),
    HourlyBenchmark(1, 423, 410, 0.226, 0.233, 1.00),
    HourlyBenchmark(2, 338, 350, 0.448, 0.444, 0.96),
    HourlyBenchmark(3, 285, 290, 0.617, 0.614, 0.96),
    HourlyBenchmark(4, 226, 230, 0.757, 0.779, 0.96),
    HourlyBenchmark(5, 164, 170, 0.866, 0.889, 0.96),
    HourlyBenchmark(6, 106, 110, 0.941, 0.955, 0.96),
    HourlyBenchmark(7, 44, 50, 0.985, 0.969, 0.96),
)


def _validated_rows(rows):
    """Validate the numeric fields used by the benchmark and its metrics."""
    try:
        validated = tuple(rows)
    except TypeError as exc:
        raise ValueError("Benchmark rows must be an iterable of HourlyBenchmark values.") from exc
    if not validated:
        raise ValueError("At least one benchmark row is required.")

    for index, row in enumerate(validated):
        if not isinstance(row, HourlyBenchmark):
            raise ValueError(f"rows[{index}] must be an HourlyBenchmark.")
        if isinstance(row.elapsed_hour, bool) or not isinstance(row.elapsed_hour, Integral):
            raise ValueError(f"rows[{index}].elapsed_hour must be an integer.")
        if row.elapsed_hour < 0:
            raise ValueError(f"rows[{index}].elapsed_hour must be non-negative.")

        for field in ("predicted_remaining_min", "reported_real_remaining_min",
                      "board_melted_fraction", "correction_k"):
            value = require_finite_number(getattr(row, field), f"rows[{index}].{field}")
            if field.endswith("_remaining_min") and value < 0:
                raise ValueError(f"rows[{index}].{field} must be non-negative.")
            if field == "board_melted_fraction" and not 0 <= value <= 1:
                raise ValueError(f"rows[{index}].{field} must be between 0 and 1.")
            if field == "correction_k" and value <= 0:
                raise ValueError(f"rows[{index}].{field} must be positive.")

        if row.water_melted_fraction is not None:
            value = require_finite_number(
                row.water_melted_fraction, f"rows[{index}].water_melted_fraction"
            )
            if not 0 <= value <= 1:
                raise ValueError(
                    f"rows[{index}].water_melted_fraction must be between 0 and 1."
                )
    return validated


def remaining_time_metrics(rows=HOURLY_BENCHMARK):
    """Return MAE, RMSE and signed bias for report-level remaining-time values."""
    rows = _validated_rows(rows)
    try:
        errors = [
            row.predicted_remaining_min - row.reported_real_remaining_min
            for row in rows
        ]
        mae = sum(abs(error) for error in errors) / len(errors)
        rmse = sqrt(sum(error * error for error in errors) / len(errors))
        bias = sum(errors) / len(errors)
    except OverflowError as exc:
        raise ValueError("Benchmark values produce unrepresentable metrics.") from exc
    return {
        "mae_min": require_finite_number(mae, "mae_min"),
        "rmse_min": require_finite_number(rmse, "rmse_min"),
        "bias_min": require_finite_number(bias, "bias_min"),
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
