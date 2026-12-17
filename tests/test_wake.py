import unittest

import numpy as np

from src.wake import run, screen


class WakeTests(unittest.TestCase):
    def test_both_flanks(self):
        x = np.array([[4.0, 13, 6], [16, 7, 11], [4, 7, 8], [8, 7, 4]])
        np.testing.assert_array_equal(screen.response(x), [7, -4, 0, 0])

    def test_support_must_recur_at_same_stations(self):
        m = np.ones((800, 800), bool)
        z = np.zeros((4, 800, 800), dtype="float32")
        h = [(0, 0, 0, 0)]
        x, y = screen.grid(h)
        col = x[0, :, 1]
        row = y[0, :, 1]
        for k, v in enumerate((12, -12, 12, 4)):
            z[k, row, col] = v
        self.assertEqual(screen.measure((z, m, m), h, False)[-2:], [17, 17])
        z[0, row[:5], col[:5]] = 0
        z[1, row[-5:], col[-5:]] = 0
        q = screen.measure((z, m, m), h, False)
        self.assertEqual(q[:5], [1, 1, 1, 0, 0])
        self.assertEqual(q[-2:], [7, 7])
        self.assertEqual(screen.measure((z, m, m), h, True)[:2], [1, 0])

    def test_release(self):
        run.check()
