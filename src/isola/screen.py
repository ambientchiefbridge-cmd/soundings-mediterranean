"""Out-of-area application of both fixed central Dalmatia screens."""

import numpy as np

from ..shoals import arcs, baseline, neck
from ..survey_tables import rows, save


def rimline(a, b, c, x, y, r, theta):
    x, y, t = np.array([x]), np.array([y]), np.array([theta])
    collar = []
    path = []
    counts = []
    for v in (a, b, c):
        collar.append(neck.rim(*v[:2], x, y, r)[0] > 2)
        path.append(neck.neck(*v, x, y, r, t)[0][0] > 2)
        counts.extend(
            [int(np.all(collar, axis=0).sum()), int(np.all(path, axis=0).sum())]
        )
        counts.append(counts[-2] * counts[-1])
    u = int((collar[1] & collar[2]).sum())
    v = int((path[1] & path[2]).sum())
    return counts + [u, v, u * v]


def run(cache, tile, out):
    old = []
    old_arc = []
    collar = []
    arc = []
    places = []
    wide = []
    local = []
    ashifts = []
    areas = []
    core = np.s_[120:1320, 120:1320]
    for v in rows(out / "grid.csv"):
        k = v["id"]
        X, Y = int(v["X"]), int(v["Y"])
        a, b, c = [
            neck.prepare(cache / f"{k}-{year}.jpg", tile, X, Y, 1440)
            for year in ("2024", "2014-2016", "2011")
        ]
        hits = neck.search(a, 1440, places, k)
        for j, (_, x, y, r, theta, *_) in enumerate(hits, 1):
            key = f"{k}_{j:02}"
            values = rimline(a, b, c, x, y, r, theta)
            collar.append([key, X - 719.5 + x, Y + 719.5 - y, x, y, r, theta, *values])
            old.append(baseline.shifted(b, c, key, x, y, values[-1], r, theta))
            local.append(baseline.shifted(a, b, key, x, y, values[5], r, theta))
            if values[5] >= 40:
                wide.append(
                    baseline.shifted(a, b, key, x, y, values[5], r, theta, wide=True)
                )
        peaks, n, m = arcs.survey(a, b)
        for j, (x, y, p, q, s, med) in enumerate(peaks, 1):
            key = f"{k}_A{j:03}"
            rays = [
                arcs.measure(f, np.array([x]), np.array([y]))[0] > 2 for f in (a, b, c)
            ]
            older = int((rays[1] & rays[2]).sum())
            old_arc.append(
                baseline.shifted(b, c, key, x, y, older, measure=arcs.measure)
            )
            arc.append(
                [
                    key,
                    X - 719.5 + x,
                    Y + 719.5 - y,
                    x,
                    y,
                    p,
                    q,
                    s,
                    med,
                    int(np.all(rays, axis=0).sum()),
                    older,
                ]
            )
            ashifts.append(baseline.shifted(a, b, key, x, y, s, measure=arcs.measure))
        wet = (a[2] <= 150) & a[1]
        areas.append(
            [
                k,
                int(wet[core].sum()),
                int((wet & b[1])[core].sum()),
                int((wet & b[1] & c[1])[core].sum()),
                len(hits),
                n,
                m,
                len(peaks),
            ]
        )
    save(out / "old_marks.csv", baseline.head, old)
    save(out / "old_arcs.csv", baseline.head, old_arc)
    save(
        out / "areas.csv",
        [
            "id",
            "wet",
            "paired",
            "triple",
            "kept",
            "arc_centres",
            "arc_peaks",
            "arc_kept",
        ],
        areas,
    )
    save(
        out / "placements.csv",
        ["id", "radius", "centres", "peaks", "collar", "directions", "geometry"],
        places,
    )
    save(
        out / "marks.csv",
        [
            "id",
            "X",
            "Y",
            "col",
            "row",
            "radius",
            "angle",
            *[
                s + "_" + v
                for s in ["first", "two", "three", "older"]
                for v in ["rim", "path", "product"]
            ],
        ],
        collar,
    )
    save(
        out / "arcs.csv",
        [
            "id",
            "X",
            "Y",
            "col",
            "row",
            "first",
            "second",
            "two",
            "median",
            "three",
            "older",
        ],
        arc,
    )
    save(out / "shifted.csv", baseline.head, local)
    save(out / "wide.csv", [*baseline.head, "best_column", "best_row"], wide)
    save(out / "arc_shifted.csv", baseline.head, ashifts)
    print(len(collar), len(arc), len(wide))
