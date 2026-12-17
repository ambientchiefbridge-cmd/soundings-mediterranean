"""Follow up two hand-picked features and the head of Garbine bay in 25 cm requests."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from pyproj.transformer import TransformerGroup
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from shapely.geometry import Point, Polygon
from shapely.ops import nearest_points

from ..survey_tables import rows, save
from .plan import root

data = root / "data/shoals"


def sample(g, x, y):
    return map_coordinates(g, [y, x], order=1)


def section(g):
    # Pixel boundaries, 0.25 m per pixel. Origin lies 0.71 m NW of D28_01.
    theta = np.deg2rad(117 + np.arange(32) * 11.25)[:, None, None]
    s = np.arange(0, 33, 2)[None, :, None]
    t = np.array([-13, -11, -1, 0, 1, 11, 13])
    x = 499.5 + 4 * (s * np.cos(theta) - t * np.sin(theta))
    y = 499.5 + 4 * (s * np.sin(theta) + t * np.cos(theta))
    assert np.max(y) < 670
    a = sample(g, x, y)
    mid = a[:, :, 2:5].mean(2)
    f1 = a[:, :, :2].mean(2)
    f2 = a[:, :, 5:].mean(2)
    delta = np.minimum(f1, f2) - mid
    score = np.median(delta[:, 6:16], axis=1)
    return [
        float(score[0]),
        int((score > score[0]).sum()),
        int((delta[0, 6:16] > 2).sum()),
    ], np.stack((mid[0], f1[0], f2[0], delta[0]), axis=1)


def arc(g, alpha):
    # Sample outward, take the last dark pixel on the contiguous arc before the bright surround.
    a = np.deg2rad(np.arange(0, 360, 5))[:, None]
    d = np.arange(0, 12.01, 0.125)
    c = np.cos(a)
    s = np.sin(a)
    p = sample(g, 499.5 + c * d * 4, 499.5 + s * d * 4)
    lo, hi = np.percentile(p[:, (d >= 4) & (d <= 11)], [15, 80])
    dark = p < lo + (hi - lo) * alpha
    # Start from the dark minimum between 5 and 8 m. Reject rays that continue out.
    j = np.argmin(p[:, (d >= 5) & (d <= 8)], axis=1) + 40
    idx = np.arange(len(d))
    k = np.argmax((idx[None, :] >= j[:, None]) & ~dark, axis=1)
    ok = (k > j) & (k < 89)
    use = ok & ((np.arange(72) < 8) | (np.arange(72) > 28))
    rad = d[k] - 0.0625
    x = rad[use] * c[use, 0]
    y = rad[use] * s[use, 0]

    def errors(v):
        return np.hypot(x - v[0], y - v[1]) - v[2]

    fit = least_squares(errors, [0, 0, 8.5], loss="soft_l1", f_scale=0.35).x
    # Search the full circumference for the brightest break on the ring.
    theta = np.deg2rad(np.arange(360))[:, None]
    rr = np.arange(20, 34)
    val = sample(
        g,
        499.5 + fit[0] * 4 + rr * np.cos(theta),
        499.5 + fit[1] * 4 + rr * np.sin(theta),
    ).mean(1)
    br = int(np.argmax(np.mean([np.roll(val, i) for i in range(-10, 11)], axis=0)))
    return [
        alpha,
        br,
        int(use.sum()),
        int(ok[8:29].sum()),
        *np.round([fit[0], -fit[1], 2 * fit[2], np.median(np.abs(errors(fit)))], 2),
    ]


def moorings(out, circle):
    centre = np.median([q[5:7] for q in circle if q[1] == 0.5], axis=0)
    origin = Point(437496 + centre[0], 4838808 + centre[1])
    offset = np.median([q[7] for q in circle if q[1] == 0.5]) / 2
    # Published y then x, with the zone digit left in the easting.
    polys = {
        "2011": [
            (5558690.46, 4838203.33),
            (5558682.41, 4838262.79),
            (5559009.43, 4838307.07),
            (5559017.48, 4838247.61),
        ],
        "2021": [
            (5558700.42, 4838254.40),
            (5558938.55, 4838284.28),
            (5558949.76, 4838194.98),
            (5558711.62, 4838165.10),
        ],
    }
    outrows = []
    for year, points in polys.items():
        for t in TransformerGroup(3907, 3765, always_xy=True).transformers:
            if t.accuracy <= 0:
                continue
            p = Polygon([t.transform(*v) for v in points])
            d = p.distance(origin)
            edge = nearest_points(origin, p)[1]
            angle = np.rad2deg(np.arctan2(origin.y - edge.y, edge.x - origin.x)) % 360
            outrows.append(
                [
                    year,
                    t.description.split(" + ")[1],
                    t.accuracy,
                    round(d, 2),
                    round(float(d - offset), 2),
                    round(float(angle), 1),
                    int(p.contains(Point(437447.5, 4838742.5))),
                ]
            )
    save(
        out / "moorings.csv",
        [
            "plan",
            "operation",
            "stated_accuracy_m",
            "ring_centre_to_field_m",
            "circle_clearance_m",
            "toward_field_deg",
            "D07_01_inside",
        ],
        sorted(outrows),
    )


def run(img, out):
    parts = []
    bay = []
    circle = []
    for q in rows(data / "spot.csv"):
        k, y = q["id"], q["series"]
        g = cv.imread(str(img / f"{k}-{y}.jpg"))[:, :, 1].astype(float)
        g = cv.GaussianBlur(g, (13, 13), 2)
        if k == "B":
            scores, profile = section(g)
            bay.append([y, round(scores[0], 2), *scores[1:]])
            parts.extend([[y, 2 * i, *np.round(r, 2)] for i, r in enumerate(profile)])
        else:
            circle.extend([[y, *arc(g, v)] for v in [0.4, 0.5, 0.6]])
    moorings(out, circle)
    contrasts = []
    for q in rows(data / "comparisons.csv"):
        k, y = q["id"], q["series"]
        g = cv.GaussianBlur(
            cv.imread(str(img / f"{k}-{y}.jpg"))[:, :, 1].astype(float), (13, 13), 2
        )
        contrasts.append([k, y, *arc(g, 0.5)])
    save(
        out / "profiles.csv",
        ["series", "along_m", "axis", "east_flank", "west_flank", "min_dark_contrast"],
        parts,
    )
    save(
        out / "tongue.csv",
        ["series", "median_dark_contrast", "higher_rotations", "dark_stations"],
        bay,
    )
    head = [
        "series",
        "threshold_fraction",
        "brightest_deg",
        "fit_rays",
        "southern_rays",
        "dx_m",
        "dy_north_m",
        "diameter_m",
        "median_abs_error_m",
    ]
    save(out / "arc.csv", head, circle)
    save(out / "other_arcs.csv", ["id", *head], contrasts)
    seams(img, out)


def seams(img, out):
    # Exploratory, picked by eye. Coordinates relative to G raster, in pixels.
    tests = [(540, 570, 675, 496), (590, 638, 721, 563), (614, 692, 725, 653)]
    table = []
    for q in rows(data / "garbine.csv"):
        y = q["series"]
        g = cv.GaussianBlur(
            cv.imread(str(img / f"G-{y}.jpg"))[:, :, 1].astype(float), (13, 13), 2
        )
        for idx, (x0, y0, x1, y1) in enumerate(tests, 1):
            angle = np.arctan2(y1 - y0, x1 - x0)
            t = np.array([-20, -16, -2, 0, 2, 16, 20])
            x = np.linspace(x0, x1, 20)[:, None] - np.sin(angle) * t
            v = np.linspace(y0, y1, 20)[:, None] + np.cos(angle) * t
            a = sample(g, x, v)
            contrast = np.minimum(a[:, :2].mean(1), a[:, 5:].mean(1)) - a[:, 2:5].mean(
                1
            )
            table.append(
                [
                    y,
                    idx,
                    x0,
                    y0,
                    x1,
                    y1,
                    round(float(np.hypot(x1 - x0, y1 - y0)) / 4, 1),
                    round(float(np.rad2deg(angle) % 360), 1),
                    int((contrast > 2).sum()),
                    round(float(np.median(contrast)), 2),
                ]
            )
    save(
        out / "seams.csv",
        [
            "series",
            "line",
            "x0",
            "y0",
            "x1",
            "y1",
            "length_m",
            "angle",
            "dark_of_20",
            "median_dark_contrast",
        ],
        table,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
