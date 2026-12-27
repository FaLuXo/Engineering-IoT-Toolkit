import unittest
from math import inf, nan

from engineering_iot.sensors import linear_calibration, moving_average


class TestSensorCalibration(unittest.TestCase):
    def test_linear_calibration(self):
        self.assertEqual(linear_calibration(5, 0, 10, 0, 100), 50)

    def test_calibration_endpoints(self):
        self.assertEqual(linear_calibration(0, 0, 10, 0, 100), 0)
        self.assertEqual(linear_calibration(10, 0, 10, 0, 100), 100)

    def test_invalid_calibration_range(self):
        with self.assertRaises(ValueError):
            linear_calibration(5, 2, 2, 0, 100)

    def test_calibration_extrapolates_outside_range(self):
        self.assertEqual(linear_calibration(15, 0, 10, 0, 100), 150)

    def test_rejects_overflowing_calibration_output(self):
        with self.assertRaises(ValueError):
            linear_calibration(1e308, 0, 1, 0, 1e308)

    def test_non_finite_calibration_input(self):
        for value in (nan, inf, -inf):
            with self.subTest(value=value), self.assertRaises(ValueError):
                linear_calibration(value, 0, 10, 0, 100)


class TestMovingAverage(unittest.TestCase):
    def test_moving_average(self):
        self.assertEqual(moving_average([2, 4, 6, 8], 3), [2, 3, 4, 6])

    def test_window_larger_than_data(self):
        self.assertEqual(moving_average([2, 4], 5), [2, 3])

    def test_invalid_window(self):
        for window in (0, -1, 1.5, True):
            with self.subTest(window=window), self.assertRaises(ValueError):
                moving_average([1, 2, 3], window)

    def test_non_finite_sample(self):
        with self.assertRaises(ValueError):
            moving_average([1, nan, 3], 2)

    def test_large_finite_samples_with_finite_average(self):
        self.assertEqual(moving_average([1e308, 1e308], 2), [1e308, 1e308])

    def test_non_iterable_samples_rejected(self):
        with self.assertRaises(ValueError):
            moving_average(42, 2)


if __name__ == "__main__":
    unittest.main()
