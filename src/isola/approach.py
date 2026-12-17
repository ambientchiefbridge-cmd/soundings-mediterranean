"""Check the approach on its own, including where an older image loses the rim."""

import numpy as np

from ..shoals import neck
from ..survey_tables import rows, save


def profiles(seq, mark):
    x, y, r = [int(mark[t]) for t in ["col", "row", "radius"]]
    theta = float(mark["angle"])
    d = seq[0][2]
    pad = max(121, int(r * 1.34 + 2) * 2 + 1)
    Y, X = np.mgrid[pad : 1440 - pad : 2, pad : 1440 - pad : 2]
    far = (X - x) ** 2 + (Y - y) ** 2 >= (2 * r) ** 2
    ok = np.all([a[1][Y, X] for a in seq], axis=0)
    ok &= (
        (np.abs(d[Y, X] - d[y, x]) <= 15) & (d[Y, X] > 1.13 * r) & (d[Y, X] < 2.65 * r)
    )
    X, Y = X[far & ok], Y[far & ok]
    pts = np.full(len(X), theta)
    p, tip = neck.neck(*seq[0], X, Y, r, pts)
    wet = np.all([w[1] for w in seq], axis=0)
    valid_sections = (
        neck.neck(np.broadcast_to(np.float32(0), wet.shape), wet, d, X, Y, r, pts)[0]
        == 0
    )
    scores = np.minimum.reduce([p, *[neck.neck(*v, X, Y, r, pts)[0] for v in seq[1:]]])
    valid = (tip <= 8) & (valid_sections.sum(axis=1) >= 5)
    hits = (scores[valid] > 2).sum(axis=1)
    target = int(mark["three_path"])
    return [
        mark["id"],
        target,
        int(far.sum()),
        len(hits),
        int(hits.max()) if len(hits) else "",
        int((hits >= target).sum()),
        int((hits >= 5).sum()),
    ]


def run(cache, tile, out):
    result = []
    for q in rows(out / "grid.csv"):
        k = q["id"]
        marks = [
            m
            for m in rows(out / "marks.csv")
            if m["id"].startswith(k + "_") and int(m["three_path"]) >= 5
        ]
        if not marks:
            continue
        seq = [
            neck.prepare(
                cache / f"{k}-{year}.jpg", tile, int(q["X"]), int(q["Y"]), 1440
            )
            for year in ("2024", "2014-2016", "2011")
        ]
        result.extend(profiles(seq, v) for v in marks)
    save(
        out / "path_baseline.csv",
        [
            "id",
            "observed",
            "tried",
            "matched",
            "max",
            "at_least_observed",
            "at_least_five",
        ],
        result,
    )
