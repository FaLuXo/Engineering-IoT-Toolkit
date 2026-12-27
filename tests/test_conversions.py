
import unittest

from engineering_iot.conversions import (
    convert_pressure,
    convert_power,
    convert_length,
    convert_mass,
)


class TestEngineeringConversions(unittest.TestCase):

    def test_pressure(self):
        self.assertAlmostEqual(
            convert_pressure(1, "bar", "pa"), 100000
        )

    def test_power(self):
        self.assertAlmostEqual(
            convert_power(1, "kw", "w"), 1000
        )

    def test_length(self):
        self.assertAlmostEqual(
            convert_length(1, "inch", "mm"), 25.4
        )

    def test_mass(self):
        self.assertAlmostEqual(
            convert_mass(1, "kg", "g"), 1000
        )

    def test_invalid_unit(self):
        with self.assertRaises(ValueError):
            convert_length(1, "m", "mile")


if __name__ == "__main__":
    unittest.main()
