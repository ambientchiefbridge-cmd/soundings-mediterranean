"""The frozen checks cover file consistency. Synthetic checks isolate sampling logic."""

import unittest
from unittest.mock import patch

import numpy as np

from src.isola import run, screen


class NorthernAdriatic(unittest.TestCase):
    def test_release(self):
        self.assertEqual(len(run.check()), 210)

    def test_each_product_must_agree_on_which_sections_pass(self):
        rays = [np.array([s]) for s in ([3, 3, 3, 0], [3, 3, 0, 3], [0, 3, 3, 3])]
        strips = [(np.array([s]), None) for s in ([3, 0, 3], [0, 3, 3], [0, 3, 3])]
        with (
            patch.object(screen.neck, "rim", side_effect=rays),
            patch.object(screen.neck, "neck", side_effect=strips),
        ):
            result = screen.rimline((), (), (), 0, 0, 24, 45)
        self.assertEqual(result, [3, 2, 6, 2, 1, 2, 1, 1, 1, 2, 2, 4])

    def test_unavailable_photography_is_missing(self):
        for q in run.read("reference"):
            if q["id"] != "D07":
                self.assertEqual((q["first"], q["two"], q["three"]), ("", "", ""))
        self.assertEqual(run.read("reference")[0]["older"], "0")

    def test_no_response_on_a_uniform_field(self):
        z = np.full((300, 300), 50, dtype="float32")
        v = z, z > 0, z
        self.assertEqual(screen.rimline(v, v, v, 150, 150, 24, 90), [0] * 12)
