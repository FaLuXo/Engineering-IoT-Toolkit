
"""Engineering unit conversion utilities."""

def _convert(value, from_unit, to_unit, units):
    """Convert a value between compatible engineering units."""
    source = from_unit.lower()
    target = to_unit.lower()

    if source not in units or target not in units:
        raise ValueError("Unsupported unit.")

    value_si = value * units[source]
    return value_si / units[target]


def convert_pressure(value, from_unit, to_unit):
    """Convert pressure: Pa, kPa, bar, psi."""
    units = {
        "pa": 1.0,
        "kpa": 1000.0,
        "bar": 100000.0,
        "psi": 6894.757293168,
    }
    return _convert(value, from_unit, to_unit, units)


def convert_power(value, from_unit, to_unit):
    """Convert power: W, kW, hp."""
    units = {
        "w": 1.0,
        "kw": 1000.0,
        "hp": 745.699871582,
    }
    return _convert(value, from_unit, to_unit, units)


def convert_length(value, from_unit, to_unit):
    """Convert length: mm, cm, m, inch."""
    units = {
        "mm": 0.001,
        "cm": 0.01,
        "m": 1.0,
        "inch": 0.0254,
    }
    return _convert(value, from_unit, to_unit, units)


def convert_mass(value, from_unit, to_unit):
    """Convert mass: g, kg, lb."""
    units = {
        "g": 0.001,
        "kg": 1.0,
        "lb": 0.45359237,
    }
    return _convert(value, from_unit, to_unit, units)
