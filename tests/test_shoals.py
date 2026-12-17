"""Analytic and frozen-data checks. No network access or archaeological labels."""

import unittest

import numpy as np

from src.shoals.arcs import measure
from src.shoals.detail import arc
from src.shoals.neck import neck
from src.shoals.run import check


class ShoalTests(unittest.TestCase):
    def test_masked_strip_is_not_usable(self):
        z = np.zeros((200, 200), np.float32)
        z[97:104, 120:146] = 20
        ok = np.ones(z.shape, bool)
        loc = [np.array([100]), np.array([100]), 24, np.array([0.0])]
        strip, _ = neck(z, ok, z, *loc)
        self.assertTrue((strip > 2).all())
        ok[97:104, 120:146] = False
        masked, _ = neck(z, ok, z, *loc)
        flat, _ = neck(z * 0, ok, z, *loc)
        self.assertTrue((masked == -45).all())
        self.assertFalse((flat == 0).any())

    def test_dark_ring_and_uniform_water(self):
        y, x = np.ogrid[-18:19, -18:19]
        d = np.hypot(x, y)
        flat = np.full(d.shape, 90.0, dtype=np.float32)
        z = np.where((d >= 4.5) & (d <= 8.5), 50, flat)
        ok = np.ones(z.shape, bool)
        point = np.array([18])
        self.assertTrue((measure((flat, ok, d), point, point) == 0).all())
        self.assertTrue((measure((z, ok, d), point, point) > 2).all())

    def test_outer_diameter_in_metres(self):
        y, x = np.ogrid[:610, :610]
        r = np.hypot(y - 499.5, x - 499.5) / 4
        g = np.where((r >= 5) & (r < 9), 30.0, 90.0)
        record = arc(g, 0.5)
        self.assertEqual(record[2], 51)
        self.assertAlmostEqual(record[6], 18.0, delta=0.25)

    def test_published_tables(self):
        self.assertEqual(len(check()), 230)


if __name__ == "__main__":
    unittest.main()
