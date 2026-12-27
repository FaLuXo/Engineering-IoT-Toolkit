"""Metrics for comparing thermal-model predictions with measured data."""

from math import sqrt

from engineering_iot._validation import require_finite_number


def comparison_metrics(predicted_c, measured_c):
    """Return MAE, RMSE and mean bias (predicted minus measured), in °C."""
    predicted = [require_finite_number(v, f"predicted_c[{i}]")
                 for i, v in enumerate(predicted_c)]
    measured = [require_finite_number(v, f"measured_c[{i}]")
                for i, v in enumerate(measured_c)]
    if not predicted or len(predicted) != len(measured):
        raise ValueError("Predicted and measured series must have equal non-zero lengths.")
    errors = [p - m for p, m in zip(predicted, measured)]
    return {
        "mae_c": sum(abs(e) for e in errors) / len(errors),
        "rmse_c": sqrt(sum(e * e for e in errors) / len(errors)),
        "bias_c": sum(errors) / len(errors),
    }
