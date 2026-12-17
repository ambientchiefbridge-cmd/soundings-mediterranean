"""Guardrail and kernel invariant tests for soundings-mediterranean."""

import os
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import acquire  # noqa: E402
import kernel  # noqa: E402


class KernelGuardrailTests(unittest.TestCase):
    def test_geometry_shapes(self):
        for flare in (0, 0.18):
            corners, samples = kernel.geometry(16, flare)
            self.assertEqual(corners.shape, (4, 2))
            self.assertEqual(samples.shape, (3, 3, 9, 2))

    def test_uniform_water_and_empty_mask_return_no_match(self):
        s = np.zeros((80, 80), dtype="float32")
        sea_true = np.ones((80, 80), dtype=bool)
        sea_false = np.zeros((80, 80), dtype=bool)
        x = np.float32([40.0])
        y = np.float32([40.0])
        a = np.float32([0.0])
        self.assertEqual(float(kernel.test(s, sea_true, x, y, a, 16, 0)[0]), -1000.0)
        self.assertEqual(float(kernel.test(s, sea_false, x, y, a, 16, 0)[0]), -1000.0)

    def test_synthetic_dark_u_shape_scores_positive(self):
        sea = np.ones((96, 96), dtype=bool)
        s = np.zeros((96, 96), dtype="float32")
        _, p = kernel.geometry(16, 0)
        outer = p[0]
        cx, cy = 48.0, 48.0
        for side in outer:
            for u, v in side:
                col = int(round(cx + u))
                row = int(round(cy + v))
                s[row - 1 : row + 2, col - 1 : col + 2] = -60.0
        smoothed = kernel.smooth(s, sea)
        score = kernel.test(
            smoothed,
            sea,
            np.float32([cx]),
            np.float32([cy]),
            np.float32([0.0]),
            16,
            0,
        )[0]
        self.assertGreater(float(score), 10.0)

    def test_smooth_constant_water(self):
        sea = np.ones((40, 40), dtype=bool)
        s = np.full((40, 40), 12.5, dtype="float32")
        out = kernel.smooth(s, sea)
        self.assertTrue(np.isfinite(out).all())
        np.testing.assert_allclose(out[5:-5, 5:-5], 12.5 / 1.0001, atol=1e-4)


class KnownDefectGuardrailTests(unittest.TestCase):
    @unittest.expectedFailure
    def test_acquire_get_creates_chips_dir(self):
        payload = zlib.compress(np.zeros((1024, 1024), dtype="<u2").tobytes())
        fake_header = {324: [0], 325: [len(payload)]}
        with tempfile.TemporaryDirectory() as tmp:
            old_cwd = os.getcwd()
            os.chdir(tmp)
            try:
                with (
                    patch.object(acquire, "header", return_value=fake_header),
                    patch.object(acquire, "fetch", return_value=payload),
                    patch.object(acquire.time, "sleep", return_value=None),
                ):
                    ok = acquire.get(
                        ({"key": "k0", "ix": 0, "iy": 0}, {"id": "f0", "url": "https://example.invalid"}, "B02")
                    )
                self.assertTrue(ok)
                self.assertTrue((Path(tmp) / "chips" / "k0_f0_B02.bin").is_file())
            finally:
                os.chdir(old_cwd)


if __name__ == "__main__":
    unittest.main()
