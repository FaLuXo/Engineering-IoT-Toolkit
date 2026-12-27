
import unittest

from engineering_iot.sensors import (
    linear_calibration,
    moving_average,
)


class TestSensorCalibration(unittest.TestCase):

    def test_linear_calibration(self):
        result = linear_calibration(5, 0, 10, 0, 100)
        self.assertEqual(result, 50)

    def test_calibration_endpoints(self):
        self.assertEqual(
            linear_calibration(0, 0, 10, 0, 100), 0
        )
        self.assertEqual(
            linear_calibration(10, 0, 10, 0, 100), 100
        )

    def test_invalid_calibration(self):
        with self.assertRaises(ValueError):
            linear_calibration(5, 2, 2, 0, 100)


class TestMovingAverage(unittest.TestCase):

    def test_moving_average(self):
        result = moving_average([2, 4, 6, 8], 3)
        self.assertEqual(result, [2, 3, 4, 6])

    def test_invalid_window(self):
        with self.assertRaises(ValueError):
            moving_average([1, 2, 3], 0)


if __name__ == "__main__":
    unittest.main()
