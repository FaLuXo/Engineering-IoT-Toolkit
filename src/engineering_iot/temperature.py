"""Temperature conversion utilities for engineering applications."""

from ._validation import require_finite_number

ABSOLUTE_ZERO_C = -273.15
ABSOLUTE_ZERO_F = -459.67


def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit; reject temperatures below absolute zero."""
    celsius = require_finite_number(celsius, "celsius")
    if celsius < ABSOLUTE_ZERO_C:
        raise ValueError("Temperature cannot be below absolute zero.")
    try:
        result = (celsius * 9 / 5) + 32
    except OverflowError as exc:
        raise ValueError("Temperature conversion result is not representable.") from exc
    return require_finite_number(result, "fahrenheit")


def fahrenheit_to_celsius(fahrenheit: float) -> float:
    """Convert Fahrenheit to Celsius; reject temperatures below absolute zero."""
    fahrenheit = require_finite_number(fahrenheit, "fahrenheit")
    if fahrenheit < ABSOLUTE_ZERO_F:
        raise ValueError("Temperature cannot be below absolute zero.")
    try:
        result = (fahrenheit - 32) * 5 / 9
    except OverflowError as exc:
        raise ValueError("Temperature conversion result is not representable.") from exc
    return require_finite_number(result, "celsius")


def celsius_to_kelvin(celsius: float) -> float:
    """Convert Celsius to Kelvin."""
    celsius = require_finite_number(celsius, "celsius")
    if celsius < ABSOLUTE_ZERO_C:
        raise ValueError("Temperature cannot be below absolute zero.")
    return require_finite_number(celsius + 273.15, "kelvin")


def kelvin_to_celsius(kelvin: float) -> float:
    """Convert Kelvin to Celsius."""
    kelvin = require_finite_number(kelvin, "kelvin")
    if kelvin < 0:
        raise ValueError("Kelvin cannot be negative.")
    return require_finite_number(kelvin - 273.15, "celsius")
