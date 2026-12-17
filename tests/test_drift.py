"""Check expected strip behaviour and consistency of frozen source manifests."""

import unittest

import numpy as np

from src.drift import offshore, run, screen


class SouthernAdriatic(unittest.TestCase):
    def test_release(self):
        self.assertEqual(len(run.check()), 236)

    def test_constant_stripe_and_one_bright_flank(self):
        loc = np.array([64])
        z = np.full((128, 128), 50.0, dtype="float32")
        im = z, z > 0, None

        def profiles():
            return [
                offshore.profile(im, loc, loc, 0),
                *[
                    screen.profile(im, loc, loc, *screen.offsets(0, wide))[0]
                    for wide in [True, False]
                ],
            ]

        for p in profiles():
            self.assertFalse(p.any())
        z[62:67] += 3
        for p in profiles():
            self.assertTrue(np.all(p == 3))
        z[46:59] += 5
        for p in profiles():
            self.assertTrue(np.all(p < 0))

    def test_each_product_must_pass_on_the_same_stations(self):
        a = np.array([[-100, 0, 4, 4, 4, 4, 4]])
        b = a[:, ::-1]
        self.assertEqual(screen.lower(a)[0], 4)
        self.assertEqual(screen.lower(b)[0], 4)
        self.assertLessEqual(screen.lower(np.minimum(a, b))[0], 2)

    def test_perturbations_do_not_rescue_a_failed_centre(self):
        q = next(
            q
            for q in run.read("sensitivity")
            if q["id"] == "F24_r02" and q["threshold"] == "2"
        )
        self.assertGreater(int(q["pass"]), 0)
        self.assertEqual(q["central_pass"], "0")

    def test_rasovatica_geometry(self):
        q = next(q for q in run.read("segments") if q["id"] == "F20_b04")
        self.assertAlmostEqual(run.distance_to_proposal(q), 130.1, places=1)
