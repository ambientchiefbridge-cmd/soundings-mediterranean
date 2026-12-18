"""Physical scale, rotations and the frozen Cyprus comparison."""

import unittest

import numpy as np

from src.brink import repeat, rooms, run


class CyprusTests(unittest.TestCase):
    def test_corners_can_be_absent(self):
        # Six-metre square with a gap at each corner on a 25 cm grid.
        h = np.array([[70.0, 70.0, 0.0, 6.0]])
        a = np.full((140, 140), 65, np.uint8)
        for x in (58, 82):
            a[x, 61:80] = 115
            a[61:80, x] = 115
        s = rooms.score(a, rooms.mesh(h))[0]
        self.assertGreater(s, 40)
        h[:, 2] += np.pi / 4
        self.assertLess(rooms.score(a, rooms.mesh(h))[0], s / 2)
        h[:, 2] += np.pi / 4
        self.assertAlmostEqual(rooms.score(a, rooms.mesh(h))[0], s)

    def test_single_edge_does_not_close(self):
        h = rooms.hypotheses(np.array([[100.0, 100.0, 0.0, 8.0]]))
        self.assertEqual(h.shape, (6, 4))
        a = np.zeros((200, 200), np.uint8)
        a[100:] = 255
        np.testing.assert_allclose(rooms.score(a, rooms.mesh(h)), 0)

    def test_equal_shift_budgets(self):
        h = np.array([[80.0, 80.0, 0.23, 6.0], [160.0, 50.0, 0.76, 8.0]])
        p, q = repeat.offsets(h)
        p = p.reshape(2, 9, 4)
        np.testing.assert_allclose(p[:, 0], h)
        np.testing.assert_allclose(
            np.linalg.norm(p[:, 1:, :2] - h[:, None, :2], axis=2), 48
        )
        q = q.reshape(2, 9, 25, 4)
        np.testing.assert_allclose(q[:, :, 12], p)
        self.assertAlmostEqual(abs(q - p[:, :, None, :]).max(), 4)

    def test_release(self):
        run.check()
