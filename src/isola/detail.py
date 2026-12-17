"""Same-year controls, and higher-resolution edge tests of seven arc peaks."""

import cv2 as cv
import numpy as np

from ..shoals import arcs, baseline, neck
from ..shoals.detail import arc
from ..survey_tables import rows, save
from .plan import source
from .screen import rimline


def run(cache, tile, out):
    control = []
    profiles = []
    shifts = []
    for q in rows(source / "controls.csv"):
        if q["series"] != "2024":
            continue
        key = q["id"]
        a, b, c = [
            neck.prepare(
                cache / f"{key}-{year}.jpg", tile, int(q["X"]), int(q["Y"]), 1440
            )
            for year in ("2024", "2014-2016", "2011")
        ]
        if key in ("D28", "Soline"):
            x, y, r, t = (785, 877, 24, 157.5) if key == "D28" else (507, 541, 40, 135)
            v = rimline(a, b, c, x, y, r, t)
            for year, img in [("2014-2016", b), ("2011", c)]:
                xx, yy = np.array([x]), np.array([y])
                rim = neck.rim(*img[:2], xx, yy, r)[0]
                strip = neck.neck(*img, xx, yy, r, np.array([t]))[0][0]
                profiles.append(
                    [
                        key,
                        year,
                        int((rim > 2).sum()),
                        int((strip > 2).sum()),
                        round(float(rim.max()), 2),
                        round(float(strip.min()), 2),
                    ]
                )
            shifts.append(baseline.shifted(b, c, key, x, y, v[-1], r, t))
            control.append(
                [
                    key,
                    "rim_path",
                    x,
                    y,
                    *([v[2], v[5], v[8]] if float(q["nonwhite"]) else [""] * 3),
                    v[-1],
                ]
            )
        else:
            x, y = (815, 914) if key == "D07" else (177, 795)
            val = np.array(
                [arcs.measure(f, np.array([x]), np.array([y]))[0] for f in (a, b, c)]
            )
            v = (np.minimum.accumulate(val, axis=0) > 2).sum(axis=1)
            older = int((np.minimum(val[1], val[2]) > 2).sum())
            shifts.append(
                baseline.shifted(b, c, key, x, y, older, measure=arcs.measure)
            )
            control.append(
                [key, "arc", x, y, *(v if float(q["nonwhite"]) else [""] * 3), older]
            )
    save(
        out / "reference.csv",
        ["id", "test", "column", "row", "first", "two", "three", "older"],
        control,
    )
    save(out / "ref_shifts.csv", baseline.head, shifts)
    save(
        out / "control_profiles.csv",
        ["id", "series", "rim", "path", "max_rim", "min_path"],
        profiles,
    )
    edges = []
    for q in rows(source / "detail.csv") + rows(source / "follow.csv"):
        k, yr = q["id"], q["series"]
        if "_A" not in k and k != "Nozdra":
            continue
        g = cv.imread(str(cache / f"{k}-{yr}.jpg"))[:, :, 1].astype(float)
        g = cv.GaussianBlur(g, (13, 13), 2)
        edges.append([k, yr, *arc(g, 0.5)])
    save(
        out / "edges.csv",
        ["id", *rows(source.parent / "shoals/arc.csv")[0].keys()],
        edges,
    )
