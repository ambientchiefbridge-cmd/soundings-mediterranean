"""Count coastal points and search the same frames for enclosed patches of shadow."""

import re

import cv2 as cv
import numpy as np

from ..furno.shelf import shifts, water
from ..survey_tables import save
from .plan import metadata


def coast(masks):
    support = sum(
        (
            cv.boxFilter(m.astype("uint8"), cv.CV_16U, (19, 19), normalize=False) >= 289
        ).astype("uint8")
        for m in masks
    )
    if np.max(support) < 2:
        return np.full(support.shape, np.inf)
    return 0.7 * cv.distanceTransform(
        (support < 2).astype("uint8"), cv.DIST_L2, cv.DIST_MASK_PRECISE
    )


def field(a):
    g = cv.cvtColor(a, cv.COLOR_BGR2GRAY)
    valid = cv.erode(((g > 1) & (g < 254)).astype("uint8"), np.ones((5, 5), "uint8"))
    return np.where(valid, cv.blur(g.astype("float32"), (13, 13)), np.nan)


def ring(a, x, y, r):
    vals = np.stack([a[v, u] for u, v in shifts(x, y, r)[1:]])
    return np.percentile(vals, 25, axis=0) - a[y, x]


def scan(a, dist, land):
    y, x = np.mgrid[286:1714:9, 286:1714:9].reshape(2, -1)
    ok = (dist[y, x] < 130) & (land[y, x] < 30)
    y, x = y[ok], x[ok]
    tests = 0
    top = []
    for r in (24, 42):
        s = ring(a, x, y, r)
        good = np.flatnonzero(np.isfinite(s))
        tests += len(good)
        keep = good[np.argsort(-s[good], kind="stable")[:150]]
        top.extend((float(s[i]), int(x[i]), int(y[i]), r) for i in keep if s[i] > 0)
    selected = []
    for value, x, y, r in sorted(top, reverse=True):
        if all(np.hypot(x - u, y - v) >= 70 for u, v, _ in selected):
            selected.append((x, y, r))
            if len(selected) == 5:
                break
    return tests, selected


def number(v):
    return round(float(v), 2) if np.isfinite(v) else ""


def main(folder, points):
    notes = metadata(folder)
    stats = []
    checks = []
    targets = []
    known = []
    total = 0
    for tile, (x0, y0) in enumerate(sorted({p[-2:] for p in points}), 1):
        imgs = [
            cv.imread(str(folder / f"n{x0}_{y0}_{yr}.jpg")) for yr in (2012, 2006, 2000)
        ]
        masks = [water(a) for a in imgs]
        dist = coast(masks)
        land = coast([~m for m in masks])
        fields = [field(a) for a in imgs]
        grid = f"G{tile:02}"
        # The primary search is restricted by a mixed-colour boundary, shared by all years.
        placements, selected = scan(fields[0], dist, land)
        stats.append(
            [
                grid,
                x0,
                y0,
                placements,
                len(selected),
                *[round(float(m.mean()), 5) for m in masks],
            ]
        )
        for pu, x, y, _, gap, a, b in points:
            if a != x0 or b != y0:
                continue
            total += 1
            q = notes.get(pu, {})
            desc = q.get("info_modal") or ""
            sea = bool(
                re.search(
                    r"mare|barc|immersion|marino|marina|natant|marittim|subacqu",
                    desc,
                    re.IGNORECASE,
                )
            )
            i, j = int((x - x0 + 200) / 0.7), int((y0 + 1200 - y) / 0.7)
            for shift, (u, v) in enumerate(shifts(i, j, 71)):
                known.append(
                    [
                        total,
                        pu,
                        grid,
                        gap,
                        int(sea),
                        shift,
                        number(dist[v, u]),
                        number(land[v, u]),
                        int(max(dist[v, u], land[v, u]) <= 30),
                    ]
                )
        for rank, (u, v, r) in enumerate(selected, 1):
            valid = []
            for shift, (x, y) in enumerate(shifts(u, v, 71)):
                vals = [number(ring(t, x, y, r)) for t in fields]
                ok = dist[y, x] < 130 and land[y, x] < 30 and "" not in vals[1:]
                checks.append([grid, rank, shift, *vals, int(ok)])
                if ok:
                    valid.append((shift, min(vals[1:])))
            tx, ty = x0 - 200 + 0.7 * (u + 0.5), y0 + 1200 - 0.7 * (v + 0.5)
            gap, pu = min((np.hypot(tx - s, ty - t), k) for k, s, t, *_ in points)
            applicable = len(valid) >= 5 and valid[0][0] == 0
            match = int(
                applicable
                and valid[0][1] > 0
                and all(z < valid[0][1] for _, z in valid[1:])
            )
            targets.append(
                [
                    grid,
                    rank,
                    round(tx, 2),
                    round(ty, 2),
                    round(0.7 * r, 1),
                    pu,
                    round(gap, 1),
                    len(valid) - int(bool(valid) and valid[0][0] == 0),
                    int(applicable),
                    match,
                ]
            )
    save(
        folder / "counts.csv",
        ["grid", "x", "y", "tests", "kept", "blue12", "blue06", "blue00"],
        stats,
    )
    save(
        folder / "known.csv",
        [
            "point",
            "pu",
            "grid",
            "grid_gap",
            "sea_words",
            "shift",
            "near_m",
            "opposite_m",
            "edge",
        ],
        known,
    )
    save(
        folder / "controls.csv",
        ["grid", "rank", "shift", "p2012", "p2006", "p2000", "usable"],
        checks,
    )
    save(
        folder / "marks.csv",
        [
            "grid",
            "rank",
            "x",
            "y",
            "radius",
            "pu",
            "gap_m",
            "shifts",
            "eligible",
            "winner",
        ],
        targets,
    )
