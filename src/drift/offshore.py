"""Search for elongated bright shoals without a shoreward endpoint."""

import numpy as np

from ..survey_tables import rows, save
from .plan import source
from .screen import prepare, years


def profile(im, x, y, j, quick=False):
    z, wet, _ = im
    theta = np.deg2rad(j * 11.25)
    c, s = np.cos(theta), np.sin(theta)
    along = np.array([-30, 0, 30] if quick else list(range(-40, 41, 10)))[:, None]
    side = np.array([-13, 0, 13])
    X = x[:, None, None] + np.rint(c * along - s * side).astype(int)
    Y = y[:, None, None] + np.rint(s * along + c * side).astype(int)
    ok = wet[Y, X].all(axis=2)
    v = z[Y, X]
    return np.where(ok, v[:, :, 1] - np.maximum(v[:, :, 0], v[:, :, 2]), -100)


def survey(k, X, Y, seq):
    a = seq[0]
    d = a[2]
    y, x = np.mgrid[122:1320:5, 122:1320:5]
    use = (d[y, x] >= 70) & (d[y, x] <= 400) & a[1][y, x]
    y, x = y[use], x[use]
    possible = []
    trials = []
    hits = []
    out = []
    for j in range(16):
        p = profile(a, x, y, j, True)
        seed = (p > 2).all(axis=1)
        g = profile(a, x[seed], y[seed], j)
        good = (g > 2).sum(1) >= 7
        score = np.partition(g[good], 2, axis=1)[:, 2]
        possible.extend(
            zip(
                np.round(score, 3).tolist(),
                x[seed][good].tolist(),
                y[seed][good].tolist(),
                [j] * len(score),
                strict=True,
            )
        )
        trials.append(
            [
                k,
                j * 11.25,
                len(x),
                int((p > -100).all(axis=1).sum()),
                int(seed.sum()),
                len(score),
            ]
        )
    for _, u, v, j in sorted(possible, reverse=True):
        if any((u - i) ** 2 + (v - l) ** 2 < 70**2 for i, l in hits):
            continue
        hits.append((u, v))
        good = (np.abs(d[y, x] - d[v, u]) <= 25) & (
            (u - x) ** 2 + (v - y) ** 2 >= 90**2
        )
        xx, yy = np.r_[u, x[good]], np.r_[v, y[good]]
        gaps = np.stack([profile(f, xx, yy, j) for f in seq])
        count = (gaps[:, 0, :] > 2).sum(1)
        prior = np.minimum(gaps[1], gaps[2])
        same = np.min(gaps, axis=0)
        rank = np.partition(same, 2, axis=1)[:, 2]
        scores = rank[1:][rank[1:] > -100]
        out.append(
            [
                f"{k}_r{len(hits):02}",
                X - 719.5 + u,
                Y + 719.5 - v,
                u,
                v,
                j * 11.25,
                round(float(d[v, u]), 1),
                *count,
                int((prior[0] > 2).sum()),
                int((same[0] > -100).sum()),
                int((same[0] > 2).sum()),
                round(float(rank[0]), 3) if rank[0] > -100 else "",
                len(x) - 1,
                int(good.sum()),
                len(scores),
                int((scores > 2).sum()),
                round(float(scores.max()), 3) if len(scores) else "",
                int((scores >= rank[0]).sum()) if rank[0] > -100 else "",
            ]
        )
        if len(hits) == 10:
            break
    return trials, out


def run(img, tile, out, only_control=False):
    trials = []
    result = []
    for v in rows(source / "pasman.csv")[:1] + (
        [] if only_control else rows(out / "grid.csv")
    ):
        k = v["id"]
        x, y = int(v["X"]), int(v["Y"])
        seq = [
            prepare(img / f"{k}-{yr}.jpg", tile, x, y, 1440)
            for yr in (("2024", *years[1:]) if k == "Pasman" else years)
        ]
        ts, rs = survey(k, x, y, seq)
        trials.extend(ts)
        result.extend(rs)
    save(
        out / "shoal_counts.csv",
        ["area", "angle", "centres", "clear_seed", "passes_seed", "passes_full"],
        trials,
    )
    save(
        out / "shoals.csv",
        [
            "id",
            "X",
            "Y",
            "col",
            "row",
            "angle",
            "shore",
            "recent",
            "middle",
            "early",
            "older_pair",
            "visible",
            "common",
            "q_all",
            "other",
            "geometry",
            "matched",
            "at_least_seven",
            "best",
            "at_least_observed",
        ],
        result,
    )
