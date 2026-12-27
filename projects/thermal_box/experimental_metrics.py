"""Metrics for comparing thermal-model predictions with measured data."""

from math import sqrt

from engineering_iot._validation import require_finite_number


def comparison_metrics(predicted_c, measured_c):
    """Return MAE, RMSE and mean bias (predicted minus measured), in °C."""
    try:
        predicted = [require_finite_number(v, f"predicted_c[{i}]")
                     for i, v in enumerate(predicted_c)]
        measured = [require_finite_number(v, f"measured_c[{i}]")
                    for i, v in enumerate(measured_c)]
    except TypeError as exc:
        raise ValueError("Predicted and measured series must be iterable.") from exc
    if not predicted or len(predicted) != len(measured):
        raise ValueError("Predicted and measured series must have equal non-zero lengths.")
    try:
        errors = [p - m for p, m in zip(predicted, measured)]
        mae = sum(abs(e) for e in errors) / len(errors)
        rmse = sqrt(sum(e * e for e in errors) / len(errors))
        bias = sum(errors) / len(errors)
    except OverflowError as exc:
        raise ValueError("Input series produce unrepresentable comparison metrics.") from exc
    return {
        "mae_c": require_finite_number(mae, "mae_c"),
        "rmse_c": require_finite_number(rmse, "rmse_c"),
        "bias_c": require_finite_number(bias, "bias_c"),
    }
