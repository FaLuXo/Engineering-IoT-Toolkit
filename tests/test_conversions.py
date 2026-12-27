import unittest
from math import inf, nan

from engineering_iot.conversions import (
    convert_pressure, convert_power, convert_length, convert_mass,
)


class TestEngineeringConversions(unittest.TestCase):
    def test_pressure(self):
        self.assertAlmostEqual(convert_pressure(1, "bar", "pa"), 100000)

    def test_power(self):
        self.assertAlmostEqual(convert_power(1, "kw", "w"), 1000)

    def test_length(self):
        self.assertAlmostEqual(convert_length(1, "inch", "mm"), 25.4)

    def test_mass(self):
        self.assertAlmostEqual(convert_mass(1, "kg", "g"), 1000)

    def test_case_and_whitespace_are_ignored(self):
        self.assertEqual(convert_length(1, " M ", "cm"), 100)

    def test_same_unit_is_identity(self):
        self.assertEqual(convert_pressure(12.5, "kpa", "kpa"), 12.5)

    def test_invalid_unit(self):
        with self.assertRaises(ValueError):
            convert_length(1, "m", "mile")

    def test_invalid_unit_type(self):
        with self.assertRaises(ValueError):
            convert_length(1, None, "m")

    def test_non_finite_value(self):
        for value in (nan, inf, -inf):
            with self.subTest(value=value), self.assertRaises(ValueError):
                convert_power(value, "w", "kw")


if __name__ == "__main__":
    unittest.main()
