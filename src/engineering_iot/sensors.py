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

    ratio = (raw_value - raw_min) / (raw_max - raw_min)
    result = engineering_min + ratio * (engineering_max - engineering_min)
    return require_finite_number(result, "calibrated result")


def moving_average(values: Iterable[float], window: int) -> list[float]:
    """Return trailing moving averages, including partial initial windows."""
    if not isinstance(window, int) or isinstance(window, bool) or window <= 0:
        raise ValueError("Window must be a positive integer.")

    samples = deque()
    total = 0.0
    results = []
    for index, value in enumerate(values):
        sample = require_finite_number(value, f"values[{index}]")
        samples.append(sample)
        total += sample
        if len(samples) > window:
            total -= samples.popleft()
        results.append(total / len(samples))
    return results
