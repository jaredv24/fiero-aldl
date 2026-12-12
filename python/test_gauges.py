"""Tests for gauges.py geometry.   Run:  python -m unittest test_gauges -v"""

import unittest

import gauges


class GeometryTests(unittest.TestCase):
    def test_fraction_and_angle(self):
        self.assertEqual(gauges.fraction(500, 0, 1000), 0.5)
        self.assertEqual(gauges.fraction(-5, 0, 10), 0.0)          # clamps
        self.assertEqual(gauges.fraction(50, 0, 10), 1.0)
        self.assertIsNone(gauges.fraction(None, 0, 10))
        self.assertEqual(gauges.angle(0), 210)                       # low end, lower left
        self.assertEqual(gauges.angle(1), -30)                       # high end, lower right
        self.assertEqual(gauges.angle(0.5), 90)                      # straight up

    def test_point(self):
        x, y = gauges.point(100, 100, 50, 90)
        self.assertAlmostEqual(x, 100)
        self.assertAlmostEqual(y, 50)                                # up is smaller y on screen

    def test_ticks(self):
        self.assertEqual(gauges.nice_ticks(0, 7000), [0, 2000, 4000, 6000])
        self.assertEqual(gauges.nice_ticks(0, 5), [0, 1, 2, 3, 4, 5])
        self.assertEqual(gauges.nice_ticks(-10, 25), [-10, 0, 10, 20])
        self.assertEqual(gauges.fmt_tick(2.5), "2.5")
        self.assertEqual(gauges.fmt_tick(2000.0), "2000")


if __name__ == "__main__":
    unittest.main()
