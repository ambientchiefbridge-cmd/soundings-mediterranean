"""A second screen for small dark arcs after seeing the Kaprije example."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np

from ..survey_tables import rows, save
from .baseline import head, shifted
from .neck import prepare
from .plan import root

data = root / "data/shoals"


def measure(a, x, y):
    z, ok, _d = a
    # 32 rays at the same orientation for all points and products
    theta = np.arange(32)[:, None] * np.pi / 16.0
    rho = np.array([1, 2, 5.5, 6.5, 7.5, 10, 11, 12])
    xx = np.rint(x[:, None, None] + rho * np.cos(theta)).astype(int)
    yy = np.rint(y[:, None, None] + rho * np.sin(theta)).astype(int)
    f = z[yy, xx]
    valid = ok[yy, xx].all(2)
    return np.where(
        valid,
        np.minimum(f[:, :, :2].mean(2), f[:, :, 5:].mean(2)) - f[:, :, 2:5].mean(2),
        -100,
    )


def survey(a, b):
    z, ok, d = a
    y, x = np.mgrid[-12:13, -12:13]
    r = np.hypot(x, y)

    def smooth(band):
        return cv.filter2D(z, -1, band.astype("float32") / band.sum())

    m = smooth((r > 5) & (r < 8.1))
    diff = np.minimum(smooth(r <= 2.5), smooth((r >= 10) & (r <= 12))) - m
    diff[(d < 12) | (d > 150) | ~ok] = -100
    diff[:120] = diff[-120:] = diff[:, :120] = diff[:, -120:] = -100
    y, x = np.where((diff > 2) & (diff == cv.dilate(diff, np.ones((15, 15), np.uint8))))
    first = measure(a, x, y)
    second = measure(b, x, y)
    both = np.minimum(first, second)
    output = []
    for i in np.where((first > 2).sum(1) >= 16)[0]:
        output.append(
            [
                int(x[i]),
                int(y[i]),
                int((first[i] > 2).sum()),
                int((second[i] > 2).sum()),
                int((both[i] > 2).sum()),
                round(float(np.median(both[i])), 2),
            ]
        )
    return output, int((ok & (d >= 12) & (d <= 150))[120:1320, 120:1320].sum()), len(x)


def run(img, tile, out):
    areas = rows(out / "areas.csv")
    results = []
    totals = []
    controls = []
    for q, v in zip(rows(out / "grid.csv"), areas, strict=True):
        k = q["id"]
        X, Y = int(q["X"]), int(q["Y"])
        a, b = [
            prepare(img / f"{k}-{v[key]}.jpg", tile, X, Y, 1440)
            for key in ["search", "check"]
        ]
        hits, n, peaks = survey(a, b)
        controls.extend(
            shifted(a, b, k, h[0], h[1], h[4], measure=measure) for h in hits
        )
        totals.append([k, n, peaks, len(hits), sum(h[4] >= 16 for h in hits)])
        results.extend([[k, X - 719.5 + p[0], Y + 719.5 - p[1], *p] for p in hits])
    save(
        out / "arcs.csv",
        ["area", "X", "Y", "column", "row", "search", "check", "same", "median_min"],
        sorted(results, key=lambda r: (-r[-2], -r[-1])),
    )
    save(
        out / "arc_counts.csv",
        ["area", "centres", "local_peaks", "search_16", "same_16"],
        totals,
    )
    save(out / "arc_shifted.csv", head, controls)
    print(len(results), "arc peaks")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
