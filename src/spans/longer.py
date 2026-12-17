"""96 m follow-up after inspection of Stipanac. A product can have either contrast sign."""

import itertools
import math

import numpy as np

from ..survey_tables import rows, save
from .fixed import observations, series
from .testbed import bands, contrast, end, raster, start, widths, years


def lattice(length):
    s = np.arange(8, length - 96 - 7, 8)
    t = np.arange(33)
    u = (s[:, None, None] + 3 * t).repeat(len(start), axis=1).reshape(-1, 33)
    v = np.rint(start[:, None] + (end - start)[:, None] * (t / 32)).astype(int)
    return u, np.tile(v, (len(s), 1)) + 160


def majority(a, b, c):
    return ((a & b) | (a & c) | (b & c)).sum(axis=1)


def sweep(seq, u, v):
    result = [0, 0, 0]
    count = -1
    peak = [""] * 6
    if not len(u):
        return [*result, *peak]
    for w in widths:
        signs = [(contrast(f, u, v, w, 1), contrast(f, u, v, w, -1)) for f in seq]
        visible = majority(*(np.isfinite(q[0]) for q in signs)) >= 25
        result[0] += len(u)
        result[1] += int(visible.sum())
        if not visible.any():
            continue
        options = [[a > 1.5, b > 1.5] for a, b in signs]
        passes = np.zeros(len(u), bool)
        for sign, cols in zip(
            itertools.product("BD", repeat=3), itertools.product(*options), strict=True
        ):
            score = majority(*cols)
            passes |= score >= 25
            score[~visible] = -1
            j = np.argmax(score)
            if score[j] > count:
                count = score[j]
                peak = [w, u[j, 0], v[j, 0] - 160, v[j, -1] - 160, "".join(sign), count]
        result[2] += int(passes.sum())
    return [*result, *peak]


def run(img, out):
    found = []
    for r in rows(out / "routes.csv"):
        k = r["id"]
        length = int(math.hypot(int(r["dx"]), int(r["dy"])))
        u, v = lattice(length)
        seq = [raster(img / f"{k}-{y}.jpg", r, length) for y in years] if len(u) else []
        found.extend([k, d, *sweep(seq, u, v + d)] for d in bands)
    save(
        out / "longer.csv",
        [
            "id",
            "band",
            "trials",
            "visible",
            "pass",
            "flank",
            "along",
            "side0",
            "side1",
            "polarity",
            "count",
        ],
        found,
    )


def repeat(img, out):
    results = []
    peaks = [q for q in rows(out / "longer.csv") if int(q["pass"])]
    routes = {r["id"]: r for r in rows(out / "routes.csv")}
    for q in peaks:
        k = q["id"]
        w, x, a, b = [int(q[c]) for c in ["flank", "along", "side0", "side1"]]
        u = x + np.arange(33) * 3
        v = 160 + np.rint(np.linspace(a, b, 33)).astype(int)
        offsets = [0] + [
            d
            for d in range(-120, 121, 4)
            if abs(d) >= 32 and min(v) + d >= w and max(v) + d <= 320 - w
        ]
        vs = v[None, :] + np.array(offsets)[:, None]
        counts = {}
        support = []
        valid = []
        for y, f in observations(img, routes[k]):
            d1, d2 = [contrast(f, u, vs, w, t) for t in [1, -1]]
            ok = np.isfinite(d1).sum(axis=1) >= 25
            bright = (d1 > 1.5).sum(axis=1)
            dark = (d2 > 1.5).sum(axis=1)
            best = np.maximum(bright, dark)
            counts[y] = (
                ("B" if bright[0] >= dark[0] else "D") + str(best[0]) if ok[0] else ""
            )
            if y in years:
                continue
            valid.append(ok)
            support.append(best >= 25)
        usable = np.sum(valid, axis=0)
        hits = np.sum(support, axis=0)
        controls = usable[1:] >= 3
        results.append(
            [
                k,
                q["band"],
                q["count"],
                usable[0],
                hits[0],
                len(offsets) - 1,
                controls.sum(),
                ((hits[1:] >= 3) & controls).sum(),
                *[counts.get(y, "") for y in [*years, *series]],
            ]
        )
    save(
        out / "repeat.csv",
        [
            "id",
            "band",
            "initial",
            "visible_products",
            "passes",
            "shifts",
            "visible",
            "pass",
            *years,
            *series,
        ],
        results,
    )
