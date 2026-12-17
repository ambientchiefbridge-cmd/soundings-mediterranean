"""Check synthetic profiles, the number of comparisons and the released table invariants."""

import unittest

import numpy as np

from src.spans import longer, run, testbed


class SpansTests(unittest.TestCase):
    def test_offline(self):
        run.check()

    def test_axis_orientation(self):
        r = {"X": 120, "Y": 50, "dx": 0, "dy": -60}
        self.assertEqual(testbed.coordinates(r, 10, 4), (124, 40))

    def test_both_flanks_and_mask(self):
        z = np.zeros((40, 17))
        z[20] = 3
        z[25, 1] = 2
        ok = np.ones_like(z, bool)
        ok[15, 2] = False
        g = testbed.contrast((z, ok), np.arange(17), np.full(17, 20), 5, 1)
        self.assertEqual((g > 2).sum(), 15)
        self.assertEqual(g[1], 1)
        self.assertEqual(g[2], -np.inf)

    def test_common_support(self):
        # Each image has thirteen good stations. Their intersection has five.
        frames = []
        for i in range(3):
            z = np.zeros((40, 17))
            z[20, :] = 4
            z[20, i * 4 : i * 4 + 4] = 0
            frames.append((z, np.ones_like(z, bool)))
        u = np.arange(17)[None, :]
        v = np.full_like(u, 20)
        row = testbed.grade(frames, u, v, 1)
        self.assertEqual((row[2], row[4], row[7]), (3, 0, 5))

    def test_long_contrast_change(self):
        z = np.zeros((40, 33))
        z[20, :] = 3
        m = np.ones_like(z, bool)
        u = np.arange(33)[None, :]
        v = np.full_like(u, 20)
        fit = longer.sweep([(z, m), (-z, m), (z * 0, m)], u, v)
        self.assertEqual(fit[:3], [3, 3, 3])
        self.assertEqual(fit[-1], 33)
        self.assertEqual(longer.sweep([(z, m), (z * 0, m), (z * 0, m)], u, v)[2], 0)

    def test_minimum_length(self):
        self.assertEqual(len(longer.lattice(111)[0]), 0)
        self.assertEqual(len(longer.lattice(112)[0]), 133)
