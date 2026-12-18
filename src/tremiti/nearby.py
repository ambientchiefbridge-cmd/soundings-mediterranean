"""Exploratory water check and nearest record, including sites away from the sea."""

import json

import cv2 as cv
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import box

from ..furno.shelf import shifts, water
from ..survey_tables import rows, save
from .plan import catalog, root


def profile(img, x, y, r):
    # Local fraction of water-like pixels in a central disk and a surrounding annulus
    a = img[y - r - 5 : y + r + 6, x - r - 5 : x + r + 6]
    b = water(a)
    q = np.arange(-r - 5, r + 6) ** 2
    dist = q[:, None] + q
    near = dist <= (r / 2) ** 2
    far = (dist >= (r - 4) ** 2) & (dist <= (r + 4) ** 2)
    valid = (a.min(2) > 1) & (a.max(2) < 254)
    if min(valid[near].mean(), valid[far].mean()) < 0.8:
        return None
    return float(b[near].mean() - b[far].mean())


def run(folder):
    src = catalog(folder)
    tree = cKDTree([(x, y) for _, x, y, _ in src])
    w = json.loads((root / "data/windows.json").read_bytes())
    atlas = [
        box(r["X"], r["Y"] - 10240, r["X"] + 10240, r["Y"])
        for r in w
        if r["zone"] == 33
    ]
    result = []
    coverage = []
    marks = rows(folder / "marks.csv")
    usable = {
        (p["grid"], p["rank"], int(p["shift"]))
        for p in rows(folder / "controls.csv")
        if int(p["usable"])
    }
    for t in rows(folder / "counts.csv"):
        x0, y0 = int(t["x"]), int(t["y"])
        grid = t["grid"]
        extent = box(x0, y0, x0 + 1000, y0 + 1000)
        coverage.append(
            [grid, round(min(extent.distance(z) for z in atlas)), int(y0 > 4659000)]
        )
        imgs = [
            cv.imread(str(folder / f"n{x0}_{y0}_{yr}.jpg")) for yr in (2012, 2006, 2000)
        ]
        for p in marks:
            if p["grid"] != grid:
                continue
            x, y = float(p["x"]), float(p["y"])
            i, j = round((x - x0 + 200) / 0.7 - 0.5), round((y0 + 1200 - y) / 0.7 - 0.5)
            for shift, (u, v) in enumerate(shifts(i, j, 71)):
                gap, k = tree.query((x + 0.7 * (u - i), y - 0.7 * (v - j)))
                diffs = [
                    profile(a, u, v, round(float(p["radius"]) / 0.7)) for a in imgs
                ]
                hits = sum(z is not None and z >= 0.30 for z in diffs)
                result.append(
                    [
                        grid,
                        p["rank"],
                        shift,
                        src[k][0],
                        round(float(gap), 1),
                        p["eligible"],
                        p["winner"],
                        int((grid, p["rank"], shift) in usable),
                        *["" if z is None else round(z, 5) for z in diffs],
                        hits,
                    ]
                )
    save(
        folder / "nearby.csv",
        [
            "grid",
            "rank",
            "shift",
            "pu",
            "gap_m",
            "eligible",
            "winner",
            "usable",
            "excess12",
            "excess06",
            "excess00",
            "hits",
        ],
        result,
    )
    save(folder / "extent.csv", ["grid", "atlas_gap_m", "tremiti"], coverage)
