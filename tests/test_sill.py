import unittest

import numpy as np

from src.sill import diagnose, edges, run


class EdgeTests(unittest.TestCase):
    def test_short_step_and_one_sided_edge(self):
        z = np.zeros((160, 160), np.uint8)
        h = np.array([[80, 80, 0, 6], [80, 80, np.pi / 2, 6]])
        z[:80] = 100
        score, ok = edges.grade(z, np.ones_like(z), h, False)
        self.assertTrue(ok.all())
        self.assertGreater(score[0], score[1])
        z[84:] = 100
        shadow, _ = edges.grade(z, np.ones_like(z), h, False)
        self.assertGreater(shadow[0], score[0])

    def test_small_white_island_is_land(self):
        photo = np.full((1600, 1600, 3), [170, 141, 55], np.uint8)
        relief = np.zeros((800, 800, 3), np.uint8)
        relief[:, :200] = 255
        relief[390:401, 395:410] = 255
        land, water = edges.zones(photo, relief)
        self.assertEqual((land[800, 800], water[800, 800]), (1, 0))
        self.assertEqual((land[800, 100], water[800, 100]), (0, 1))

    def test_angle_wrap_and_distance(self):
        ref = {"e1": 0, "n1": 0, "e2": 10, "n2": 0}
        self.assertTrue(
            diagnose.match(np.array([4]), np.array([2]), np.array([177]), [ref])[0]
        )
        self.assertFalse(
            diagnose.match(np.array([16]), np.array([2]), np.array([177]), [ref])[0]
        )

    def test_release(self):
        run.check()
