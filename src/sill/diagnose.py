"""Overlap diagnostics against hand-read reference traces, never surveyed control points."""

import math

import numpy as np

from ..survey_tables import rows, save
from ..wake import screen
from . import edges
from .plan import data, root


def error(x, y, t, ref):
    a, b, c, d = [float(ref[q]) for q in ["e1", "n1", "e2", "n2"]]
    u, v = c - a, d - b
    if u * u + v * v == 0:
        return np.hypot(x - a, y - b), np.zeros_like(x)
    q = np.clip(((x - a) * u + (y - b) * v) / (u * u + v * v), 0, 1)
    return np.hypot(x - a - q * u, y - b - q * v), np.abs(
        (t - math.degrees(math.atan2(v, u)) + 90) % 180 - 90
    )


def match(x, y, t, refs, radius=4):
    return np.logical_or.reduce(
        [
            (dist <= radius) & (angle <= 25)
            for dist, angle in (error(x, y, t, q) for q in refs)
        ]
    )


def original(folder, r):
    img = screen.photos(folder, r["id"])
    h = screen.candidates(r, None, None, "neck")
    x, y = screen.grid(h)
    ok = img[1][y, x].all(axis=-1)
    valid = ok.sum(axis=-1) >= 13
    g = screen.response(img[0][:3, y, x])
    pos = (g > 4) & ok
    neg = (g < -4) & ok
    support = np.where((pos.sum(2) >= neg.sum(2))[:, :, None], pos, neg)
    common = support.all(0).sum(1)
    score = common * 10000 + support[:2].all(0).sum(1) * 100 + support[0].sum(1)
    best = screen.measure(img, h, False)
    j = np.where(valid, score, -1).argmax()
    assert best[-2] == common[j]
    grid = np.array(h)[:, :3]
    old = []
    for i in np.argsort(-score, kind="stable"):
        if valid[i] and all(math.dist(grid[i, :2], grid[l, :2]) >= 10 for l in old):
            old.append(i)
            if len(old) >= 10:
                break
    return grid, valid, common, grid[old]


def run(folder, out):
    results = []
    sensitivity = []
    heads = rows(root / "data/wake/heads.csv") + rows(out / "heads.csv")
    refs = rows(data / "references.csv")
    proposals = rows(out / "edges.csv")
    for k, group in dict.fromkeys(
        (q["id"], q["source"].startswith("Museum")) for q in refs
    ):
        r = next(h for h in heads if h["id"] == k)
        markers = [
            q
            for q in refs
            if q["id"] == k and q["source"].startswith("Museum") == group
        ]
        tag = k + "-museum" if group else k
        if not markers:
            continue
        grid, valid, common, old = original(folder / "img", r)
        ranked = np.array(
            [
                [float(q[key]) for key in ("east", "north", "angle")]
                for q in proposals
                if q["id"] == k and q["mode"] == "land" and q["role"] == "head"
            ]
        )
        im, relief = edges.load(folder, k)
        land = edges.zones(im, relief)[0]
        top = common[valid].max()
        for m in markers:
            dist, angle = error(*grid.T, m)
            selected = (dist <= 4) & (angle <= 25) & valid
            results.append(
                [
                    tag,
                    m["type"],
                    len(grid),
                    valid.sum(),
                    top,
                    (common[valid] >= 12).sum(),
                    round(dist.min(), 2),
                    round(angle.min(), 2),
                    selected.sum(),
                    common[selected].max() if selected.any() else "",
                    *[
                        next((i for i, v in enumerate(match(*h.T, [m]), 1) if v), "")
                        for h in [old, ranked]
                    ],
                ]
            )
        # Translate the entire tracing in 4 m steps. Keep all reference midpoints on land in the same search circle.
        mx, my = np.array(
            [
                [
                    (float(q["e1"]) + float(q["e2"])) / 2,
                    (float(q["n1"]) + float(q["n2"])) / 2,
                ]
                for q in markers
            ]
        ).T
        a, b = np.mgrid[-132:133:4, -132:133:4].reshape(2, -1)
        X, Y = mx + a[:, None], my + b[:, None]
        good = (
            (X**2 + Y**2 <= 66**2)
            & (
                land[
                    np.rint(799.5 - 4 * Y).astype(int),
                    np.rint(799.5 + 4 * X).astype(int),
                ]
                == 1
            )
        ).all(axis=1) & (a * a + b * b >= 20**2)
        for mode, h in [("earlier", old), ("revised", ranked)]:
            x, y, t = h.T
            for radius in [2, 4, 6]:
                shifts = match(x - a[good, None], y - b[good, None], t, markers, radius)
                hit = match(x, y, t, markers, radius)
                for cut in [1, 3, 5, 10]:
                    sensitivity.append(
                        [
                            tag,
                            mode,
                            radius,
                            cut,
                            min(len(h), cut),
                            int(hit[:cut].any()),
                            good.sum(),
                            shifts[:, :cut].any(axis=1).sum(),
                        ]
                    )
    save(
        out / "failure.csv",
        [
            "id",
            "type",
            "tried",
            "eligible",
            "best_joint",
            "passes",
            "min_m",
            "min_deg",
            "eligible_near",
            "best_near",
            "old_rank",
            "rank",
        ],
        results,
    )
    save(
        out / "sensitivity.csv",
        ["id", "method", "metres", "limit", "returned", "hit", "shifts", "shift_hits"],
        sensitivity,
    )
