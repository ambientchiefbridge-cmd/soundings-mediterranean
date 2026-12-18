import unittest

import numpy as np

from src.furno import shelf, troughs
from src.furno.run import edge, read


class Shelf(unittest.TestCase):
    def test_connected(self):
        z = np.array([[-300, -125, 0], [0, 0, 0], [-123, -118, 0]])
        self.assertEqual(
            shelf.ocean(z, 120).tolist(),
            [[True, True, False], [False] * 3, [False] * 3],
        )

    def test_trough(self):
        p = np.zeros((75, 75), "float32")
        p[:, 37] = -3
        self.assertEqual(troughs.score(p, 37, 37, 0, 10), 3)
        self.assertLessEqual(troughs.score(p, 37, 37, 90, 10), 0)
        p[37, 37] = np.nan
        self.assertTrue(np.isnan(troughs.score(p, 37, 37, 0, 10)))

    def test_cliff(self):
        m = np.zeros((121, 121), bool)
        m[:, 50:] = True
        a = shelf.distance_to_water([m, m, ~m])
        self.assertLess(a[60, 35], 20)
        self.assertGreater(a[60, 35], 5)
        self.assertFalse(edge({"nearest_m": "", "opposite_m": "0"}))
        self.assertFalse(edge({"nearest_m": "2", "opposite_m": "38"}))

    def test_geography(self):
        val = read("validation")
        self.assertEqual(
            {p["pu"] for p in val if p["shift"] == "0" and not edge(p)}, {"105", "108"}
        )
        self.assertEqual(
            len(
                [p for p in read("rotunda") if p["source"] == "hypothesis" and edge(p)]
            ),
            4,
        )
        self.assertIn("108", [p["pu"] for p in read("alternate") if int(p["flag"])])

    def test_coverage(self):
        a = [
            p for p in read("neighbors") if p["pu"] != p["anchor"] and p["shift"] == "0"
        ]
        self.assertEqual(len(a), 39)
        self.assertEqual(
            {p["pu"] for p in a if int(p["median"]) >= 80},
            {"994", "975", "993", "1722"},
        )
        self.assertIn(
            "PU_1722",
            [p["pu"] for p in read("lexicon") if p["past"] == p["water"] == "1"],
        )
