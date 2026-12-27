"""Sensor calibration and data processing utilities."""

from collections import deque
from collections.abc import Iterable

from ._validation import require_finite_number


def linear_calibration(
    raw_value: float,
    raw_min: float,
    raw_max: float,
    engineering_min: float,
    engineering_max: float,
) -> float:
    """Convert a raw sensor value into an engineering unit.

    Values outside the calibration interval are linearly extrapolated.
    """
    raw_value, raw_min, raw_max, engineering_min, engineering_max = (
        require_finite_number(value, name)
        for value, name in (
            (raw_value, "raw_value"),
            (raw_min, "raw_min"),
            (raw_max, "raw_max"),
            (engineering_min, "engineering_min"),
            (engineering_max, "engineering_max"),
        )
    )
    if raw_max == raw_min:
        raise ValueError("Calibration range cannot be zero.")

    try:
        ratio = (raw_value - raw_min) / (raw_max - raw_min)
        result = engineering_min + ratio * (engineering_max - engineering_min)
    except OverflowError as exc:
        raise ValueError("Calibration inputs produce an unrepresentable result.") from exc
    return require_finite_number(result, "calibrated result")


def moving_average(values: Iterable[float], window: int) -> list[float]:
    """Return trailing moving averages, including partial initial windows."""
    if not isinstance(window, int) or isinstance(window, bool) or window <= 0:
        raise ValueError("Window must be a positive integer.")

    try:
        iterator = iter(values)
    except TypeError as exc:
        raise ValueError("Values must be an iterable of finite real numbers.") from exc

    samples = deque()
    results = []
    for index, value in enumerate(iterator):
        sample = require_finite_number(value, f"values[{index}]")
        samples.append(sample)
        if len(samples) > window:
            samples.popleft()

        # Scaling before summation avoids overflowing when large finite samples
        # have a representable average (for example, [1e308, 1e308]).
        scale = max(abs(item) for item in samples)
        if scale == 0:
            average = 0.0
        else:
            average = (sum(item / scale for item in samples) / len(samples)) * scale
        results.append(require_finite_number(average, f"moving_average[{index}]"))
    return results
