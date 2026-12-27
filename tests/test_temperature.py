
import unittest

from engineering_iot.temperature import (
    celsius_to_fahrenheit,
    fahrenheit_to_celsius,
    celsius_to_kelvin,
    kelvin_to_celsius,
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

    def test_below_absolute_zero(self):
        with self.assertRaises(ValueError):
            celsius_to_kelvin(-300)

    def test_negative_kelvin(self):
        with self.assertRaises(ValueError):
            kelvin_to_celsius(-5)


if __name__ == "__main__":
    unittest.main()
