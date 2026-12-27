"""Shared validation helpers for public numerical APIs."""

from math import isfinite
from numbers import Real


def require_finite_number(value: Real, name: str) -> float:
    """Return a finite float, rejecting booleans and non-real inputs."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a finite real number.")
    try:
        result = float(value)
    except (OverflowError, TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite real number.") from exc
    if not isfinite(result):
        raise ValueError(f"{name} must be a finite real number.")
    return result
