
"""Sensor calibration and data processing utilities."""

from collections import deque
from collections.abc import Iterable


def linear_calibration(
    raw_value: float,
    raw_min: float,
    raw_max: float,
    engineering_min: float,
    engineering_max: float,
) -> float:
    """Convert a raw sensor value into an engineering unit."""
    if raw_max == raw_min:
        raise ValueError("Calibration range cannot be zero.")

    ratio = (raw_value - raw_min) / (raw_max - raw_min)

    return engineering_min + ratio * (
        engineering_max - engineering_min
    )


def moving_average(values: Iterable[float], window: int) -> list[float]:
    """Smooth sensor readings using a moving average."""
    if not isinstance(window, int) or isinstance(window, bool) or window <= 0:
        raise ValueError("Window must be a positive integer.")

    samples = deque()
    total = 0.0
    results = []

    for value in values:
        sample = float(value)
        samples.append(sample)
        total += sample

        if len(samples) > window:
            total -= samples.popleft()

        results.append(total / len(samples))

    return results
