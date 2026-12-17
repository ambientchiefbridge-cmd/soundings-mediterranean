"""Test two proposed alignments against visible white water in a modern cove."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from pyproj import Transformer
from selectors_coast import save

grid = Transformer.from_crs(3003, 7791, always_xy=True)
acqua = np.array(grid.transform(1431833, 4500513))
lu = np.array(grid.transform(1432053, 4500317))
summit = np.array([436062.5, 4497740.0])
other = np.array(
    Transformer.from_crs(4326, 7791, always_xy=True).transform(
        8 + 11 / 60 + 36 / 3600, 40 + 39 / 60 + 9 / 3600
    )
)
origin = np.array([431689, 4500638])
theta = np.radians(34.0)
along = np.array([np.cos(theta), -np.sin(theta)])
across = np.array([-np.sin(theta), -np.cos(theta)])


def uv(xy):
    return (xy - origin) @ along, (xy - origin) @ across


def offset(p, q, u):
    x, y = uv(p)
    a, b = uv(q)
    return y + (u - x) * (b - y) / (a - x)


def section(a, u, d):
    xx = origin[0] + u * along[0] + d * across[0]
    yy = origin[1] + u * along[1] + d * across[1]
    return cv.remap(
        a,
        ((xx - 431460) * len(a) / 480 - 0.5).astype("float32"),
        ((4500800 - yy) * len(a) / 480 - 0.5).astype("float32"),
        cv.INTER_LINEAR,
    )


def sample(folder, e):
    a = cv.imread(str(folder / f"cove-{e}.jpg"))
    # Suppress small glints before measuring white water or the pale lane.
    z = cv.GaussianBlur(a[:, :, 1].astype("float32"), (0, 0), 0.8 * len(a) / 480)
    return section(z, *np.meshgrid(np.arange(-140, 51), np.arange(-65, 86)))


def run(folder, out):
    samples = []
    peaks = []
    sensitivity = []
    # Sections perpendicular to the lane, avoiding the land and most moorings.
    # Direction, limits, dates of visible crests and offsets chosen by inspection.
    for e in ["54", "68", "97", "ikonos", "06", "10", "13", "16", "19", "coast", "25"]:
        z = sample(folder, e)
        for u in range(-110, -79):
            k = np.median(z[:, u + 138 : u + 143], axis=1)
            j = np.argmax(k[45:101]) + 45
            d1 = offset(acqua, lu, u)
            d2 = offset(acqua, summit, u)
            p = j - 65
            samples.append(
                [
                    e,
                    u,
                    p,
                    round(float(k[j]), 2),
                    round(float(k[j] - np.median(k[45:101])), 2),
                    round(d1, 2),
                    round(d2, 2),
                ]
            )
        group = [r for r in samples if r[0] == e]
        vals = np.asarray([r[2:] for r in group])
        peaks.append(
            [
                e,
                *[
                    round(float(x), 2)
                    for x in [
                        *np.percentile(vals[:, 0], [25, 50, 75]),
                        np.median(vals[:, 2]),
                        np.median(abs(vals[:, 0] - vals[:, 3])),
                        np.median(abs(vals[:, 0] - vals[:, 4])),
                    ]
                ],
            ]
        )
    for e in ["97", "25"]:
        u, pk = np.array([r[1:3] for r in samples if r[0] == e]).T
        for name, p in [("record", acqua), ("rounded_catalogue", other)]:
            for radius in [0, 5, 10, 20]:
                for dest, q in [("tower", lu), ("hill", summit)]:
                    gaps = []
                    for a in np.arange(0, 360, 5) if radius else [0]:
                        b = p + radius * np.array(
                            [np.cos(np.radians(a)), np.sin(np.radians(a))]
                        )
                        gaps.append(np.median(abs(offset(b, q, u) - pk)))
                    sensitivity.append(
                        [
                            e,
                            name,
                            radius,
                            dest,
                            round(float(min(gaps)), 2),
                            round(float(max(gaps)), 2),
                        ]
                    )
    save(
        out / "crossings.csv",
        [
            "layer",
            "station",
            "peak_offset",
            "green",
            "excess",
            "tower_line",
            "hill_line",
        ],
        samples,
    )
    save(
        out / "peak.csv",
        ["layer", "p25", "median", "p75", "excess", "tower_gap", "hill_gap"],
        peaks,
    )
    save(
        out / "sensitivity.csv",
        [
            "layer",
            "centre",
            "radius",
            "target",
            "smallest_median_gap",
            "largest_median_gap",
        ],
        sensitivity,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
