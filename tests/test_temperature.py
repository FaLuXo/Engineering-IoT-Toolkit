import unittest
from math import inf, nan

from engineering_iot.temperature import (
    celsius_to_fahrenheit, fahrenheit_to_celsius,
    celsius_to_kelvin, kelvin_to_celsius,
)


class TestTemperatureConversions(unittest.TestCase):
    def test_celsius_to_fahrenheit(self):
        self.assertAlmostEqual(celsius_to_fahrenheit(100), 212)

    def test_fahrenheit_to_celsius(self):
        self.assertAlmostEqual(fahrenheit_to_celsius(32), 0)

    def test_celsius_to_kelvin(self):
        self.assertAlmostEqual(celsius_to_kelvin(0), 273.15)

    def test_kelvin_to_celsius(self):
        self.assertAlmostEqual(kelvin_to_celsius(273.15), 0)

    def test_absolute_zero_boundaries(self):
        self.assertAlmostEqual(celsius_to_kelvin(-273.15), 0)
        self.assertAlmostEqual(celsius_to_fahrenheit(-273.15), -459.67)
        self.assertAlmostEqual(fahrenheit_to_celsius(-459.67), -273.15)

    def test_below_absolute_zero_in_all_scales(self):
        for function, value in (
            (celsius_to_fahrenheit, -273.16),
            (celsius_to_kelvin, -273.16),
            (fahrenheit_to_celsius, -459.68),
            (kelvin_to_celsius, -0.001),
        ):
            with self.subTest(function=function.__name__), self.assertRaises(ValueError):
                function(value)

    def test_non_finite_temperature(self):
        for function in (
            celsius_to_fahrenheit, fahrenheit_to_celsius,
            celsius_to_kelvin, kelvin_to_celsius,
        ):
            for value in (nan, inf, -inf):
                with self.subTest(function=function.__name__, value=value), self.assertRaises(ValueError):
                    function(value)

    def test_overflowing_conversion_rejected(self):
        with self.assertRaises(ValueError):
            celsius_to_fahrenheit(1e308)


if __name__ == "__main__":
    unittest.main()
