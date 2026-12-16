"""Synthetic stress test. Uses no archaeological labels and cannot yield a probability of antiquity."""

import sys
from pathlib import Path

import numpy as np
from rings import radii, scan, search


def run(dest):
    rng = np.random.default_rng(17891)
    out = []
    y, x = np.mgrid[-52:53, -52:53]
    for r in radii:
        for i in range(32):
            cx, cy = rng.uniform(-1.5, 1.5, 2)
            # Grid phase changes by trial. Centre pixel is index 52.
            D = np.hypot(x - cx, y - cy)
            slope = rng.uniform(-0.018, 0.018, 2)
            a = -6 + x * slope[0] + y * slope[1] + rng.normal(0, 0.055, size=D.shape)
            for kind, bump in [
                ("plain", 0),
                ("low bank", 0.22 * np.exp(-0.5 * ((D - r) / 1.2) ** 2)),
                ("high bank", 0.6 * np.exp(-0.5 * ((D - r) / 1.2) ** 2)),
                ("hollow", -0.95 / (1 + np.exp((D - r) / 0.7))),
                (
                    "patch with gap",
                    0.88 / (1 + np.exp((D - r - 2) / 0.9))
                    - 0.95 / (1 + np.exp((D - r + 2) / 0.9)),
                ),
                ("missing strip", np.where(abs(x) < 2, -99999.0, 0)),
            ]:
                _, hits = search((a + bump).astype("float32"))
                same = [
                    h
                    for h in hits
                    if h[5] == r and np.hypot(h[3] - cx - 52, h[4] - cy - 52) <= 3
                ]
                out.append(
                    [kind, r, i, len(hits), max([h[0] for h in same], default=0)]
                )
    scan.write(
        dest / "controls.csv", "scenario radius trial total_hits recovered_spokes", out
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
