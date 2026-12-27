"""Engineering unit conversion utilities."""

from ._validation import require_finite_number


def _convert(value, from_unit, to_unit, units):
    """Convert a finite numeric value between compatible engineering units."""
    value = require_finite_number(value, "value")
    if not isinstance(from_unit, str) or not isinstance(to_unit, str):
        raise ValueError("Units must be strings.")
    source = from_unit.strip().lower()
    target = to_unit.strip().lower()
    if source not in units or target not in units:
        raise ValueError("Unsupported unit.")
    value_si = value * units[source]
    result = value_si / units[target]
    return require_finite_number(result, "converted result")


def convert_pressure(value, from_unit, to_unit):
    """Convert pressure: Pa, kPa, bar, psi."""
    return _convert(value, from_unit, to_unit, {
        "pa": 1.0, "kpa": 1000.0, "bar": 100000.0,
        "psi": 6894.757293168,
    })


def convert_power(value, from_unit, to_unit):
    """Convert power: W, kW, hp (mechanical horsepower)."""
    return _convert(value, from_unit, to_unit, {
        "w": 1.0, "kw": 1000.0, "hp": 745.699871582,
    })


def convert_length(value, from_unit, to_unit):
    """Convert length: mm, cm, m, inch."""
    return _convert(value, from_unit, to_unit, {
        "mm": 0.001, "cm": 0.01, "m": 1.0, "inch": 0.0254,
    })


def convert_mass(value, from_unit, to_unit):
    """Convert mass: g, kg, lb (avoirdupois)."""
    return _convert(value, from_unit, to_unit, {
        "g": 0.001, "kg": 1.0, "lb": 0.45359237,
    })
