"""Deterministic sensitivity experiment on copies of the grid. No synthetic site data are exported."""

import sys, numpy as np, cv2 as cv
from pathlib import Path
from boxes import fit
from giens import scan, mosaic, west, north, width, height


def assess(z, dest):
    rng = np.random.default_rng(94207)
    # Use tiles far from land or gaps. Draw the box pose independently of the template grid.
    shore = np.argmax(cv.medianBlur(z, 5) >= -0.3, axis=1)
    sea = cv.erode(((z < -1.5) & (z > -10)).astype("uint8"), np.ones((47, 47), "uint8"))
    yy, xx = np.where(sea[1350:2050])
    yy += 1350
    keep = (shore[yy] - xx >= 30) & (shore[yy] - xx <= 450)
    xx, yy = xx[keep], yy[keep]
    take = rng.choice(len(xx), size=400, replace=False)
    xx, yy = xx[take], yy[take]
    rr, cc = np.mgrid[-24:25, -24:25]
    tile = z[yy[:, None, None] + rr, xx[:, None, None] + cc]
    assert (tile[:, 1:-1, 1:-1] < -1.5).all()
    # Distance to the nearest side of a rectangle at a random subpixel centre.
    t = rng.uniform(0, np.pi, len(xx))[:, None, None]
    dx = cc - rng.uniform(-0.5, 0.5, len(xx))[:, None, None]
    dy = rr - rng.uniform(-0.5, 0.5, len(xx))[:, None, None]
    lengths = np.array([(12, 12), (18, 12), (24, 18), (24, 24)])[
        rng.integers(4, size=len(xx))
    ]
    u = np.abs(np.cos(t) * dx - np.sin(t) * dy) - lengths[:, 0, None, None] / 2
    v = np.abs(np.sin(t) * dx + np.cos(t) * dy) - lengths[:, 1, None, None] / 2
    dist = np.hypot(np.maximum(u, 0), np.maximum(v, 0)) + np.minimum(
        np.maximum(u, v), 0
    )
    # Look for any crossing within 4 m of the generating centre on the original trial lattice.
    n, row, col = np.where(
        ((xx[:, None, None] + cc) % 3 == 0)
        & ((yy[:, None, None] + rr) % 3 == 0)
        & (np.hypot(dx, dy) <= 4)
    )
    rows = []
    for thick in (1, 2, 3):
        for rise in (0, 0.3, 0.6, 1.0):
            composite = (
                (tile + rise * (np.abs(dist) <= thick / 2))
                .astype("float32")
                .reshape(-1, 49)
            )
            scores = fit(composite, col, row + 49 * n)[0]
            peak = np.full(len(xx), -np.inf)
            np.maximum.at(peak, n, scores)
            assert np.isfinite(peak).all()
            rows.append(
                [
                    thick,
                    rise,
                    len(peak),
                    int((peak >= 0.15).sum()),
                    round(float(np.median(peak)), 4),
                ]
            )
    scan.write(
        dest / "recovery.csv", "width_m height_m trials above_015 median_best_m", rows
    )
    print(rows)


if __name__ == "__main__":
    tiles, dest = map(Path, sys.argv[1:])
    assess(mosaic(tiles, west, north, width, height), dest)
