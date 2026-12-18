"""Small synthetic tests, independent of cached survey files."""

import unittest

import numpy as np

from src.tremiti import openings, sea
from src.tremiti.run import rank


class CoastalTests(unittest.TestCase):
    def test_bridge(self):
        z = np.array([[0.0, -90.0, 0.0], [-60.0, -75.0, -60.0]])
        a, b = (0, 0), (0, 2)
        self.assertEqual(sea.critical(z, a, b), 75.0)
        band, contact = sea.connection_band(z, 75.0, a, b)
        self.assertTrue(band[1, 1] and contact[1, 1])
        self.assertEqual(contact.sum(), 1)
        self.assertEqual(sea.critical(z, a, a), 0)

    def test_diagonals_and_missing(self):
        z = np.array([[0.0, np.nan], [np.nan, 0.0]])
        self.assertIsNone(sea.critical(z, (0, 0), (1, 1)))
        self.assertEqual(sea.critical(z, (0, 0), (1, 1), True), 0)

    def test_flat_and_dark(self):
        a = np.full((96, 96), 100.0)
        self.assertEqual(openings.ring(a, 48, 48, 42), 0.0)
        a[48, 48] = 25.0
        self.assertEqual(openings.ring(a, 48, 48, 42), 75.0)
        a[48, 90] = np.nan
        self.assertTrue(np.isnan(openings.ring(a, 48, 48, 42)))

    def test_worse_year_and_ties(self):
        group = [
            {"usable": "1", "shift": str(i), "p2006": "5", "p2000": "6"}
            for i in range(5)
        ]
        self.assertEqual(rank(group), (True, False))
        group[0]["p2006"] = "9"
        self.assertEqual(rank(group), (True, True))
        group[0]["p2000"] = "-1"
        self.assertEqual(rank(group), (True, False))
        group[2]["usable"] = "0"
        self.assertEqual(rank(group), (False, False))
