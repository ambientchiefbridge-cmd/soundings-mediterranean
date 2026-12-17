"""Search for shore-connected strips independently of any annular image feature."""

import numpy as np

from ..shoals.neck import prepare as prepare_photo
from ..survey_tables import rows, save
from .plan import source

years = ("2023", "2014-2016", "2011")


def prepare(path, tile, x, y, size):
    """Mask the wider provider mark in the early 1,440 m frames."""
    z, good, d = prepare_photo(path, tile, x, y, size)
    if path.stem.endswith("-2011"):
        assert size == 1440
        good[615:825, 478:962] = False
    return z, good, d


def offsets(theta, wide=False):
    c, s = np.cos(theta), np.sin(theta)
    u = np.arange(0, 31, 5)[:, None]
    v = np.array([-17, -12, -1, 1, 12, 17] if wide else [-10, -7, -1, 1, 7, 10])
    return np.rint(u * c - v * s).astype(int), np.rint(u * s + v * c).astype(int)


def profile(im, x, y, dx, dy):
    z, water, _ = im
    X = x[:, None, None] + dx
    Y = y[:, None, None] + dy
    good = water[Y, X].all(axis=2)
    g = z[Y, X]
    gap = (
        g[:, :, 2]
        + g[:, :, 3]
        - np.maximum(g[:, :, 0] + g[:, :, 1], g[:, :, 4] + g[:, :, 5])
    ) * 0.5
    return np.where(good, gap, -100), good


def lower(gap):
    # Allow two missing or shaded stations out of seven.
    return np.partition(gap, 2, axis=1)[:, 2]


def survey(key, E, N, seq, wide=False):
    lo, hi, back = (18, 38, 40) if wide else (8, 22, 23)
    style = "broad" if wide else "narrow"
    a, b, c = seq
    d = a[2]
    yy, xx = np.mgrid[121:1320:3, 121:1320:3]
    ok = (d[yy, xx] >= lo) & (d[yy, xx] <= hi) & a[1][yy, xx]
    xx, yy = xx[ok], yy[ok]
    d0 = d[yy, xx]
    scores = []
    trials = []
    for j in range(32):
        theta = j * np.pi / 16
        dx, dy = offsets(theta, wide)

        def at(m, theta=theta):
            return d[yy + round(m * np.sin(theta)), xx + round(m * np.cos(theta))]

        keep = (np.minimum(at(-16), at(-back)) <= 5) & (at(30) >= d0 + 18)
        x, y = xx[keep], yy[keep]
        g0, v0 = profile(a, x, y, dx, dy)
        passed = (g0 > 2).sum(1)
        good = passed >= 5
        trials.append(
            [
                key,
                style,
                j * 11.25,
                len(xx),
                len(x),
                int((v0.sum(1) >= 5).sum()),
                int(good.sum()),
            ]
        )
        i = np.flatnonzero(good)
        if len(i):
            rank = lower(g0[i])
            strength = np.median(g0[i], axis=1)
            scores.extend(
                zip(
                    np.round(rank, 3).tolist(),
                    np.round(strength, 3).tolist(),
                    x[i].tolist(),
                    y[i].tolist(),
                    [j] * len(i),
                    strict=True,
                )
            )
    hits = []
    test = []
    for _, _, x, y, j in sorted(scores, reverse=True):
        t = j * np.pi / 16
        px, py = x + 15 * np.cos(t), y + 15 * np.sin(t)
        if any((px - u) ** 2 + (py - v) ** 2 < 35**2 for u, v in hits):
            continue
        hits.append((px, py))

        # Translate the fixed strip to other geometrically similar starts in this square.
        def shift(m, t=t):
            return d[yy + round(m * np.sin(t)), xx + round(m * np.cos(t))]

        near = (np.abs(d0 - d[y, x]) <= 5) & ((xx - x) ** 2 + (yy - y) ** 2 >= 50**2)
        allowed = (np.minimum(shift(-16), shift(-back)) <= 5) & (shift(30) >= d0 + 18)
        pick = near & allowed
        xs, ys = np.r_[x, xx[pick]], np.r_[y, yy[pick]]
        vals = [profile(im, xs, ys, *offsets(t, wide)) for im in seq]
        gaps = np.stack([p[0] for p in vals])
        common = np.logical_and.reduce([p[1] for p in vals]).sum(1)
        count = np.sum(gaps[:, 0, :] > 2, axis=1)
        earlier = np.minimum(gaps[1], gaps[2])
        triple = np.minimum(gaps[0], earlier)
        n = int((triple[0] > 2).sum())
        ranks = lower(triple)
        use = common >= 5
        use[0] = False
        baseline = ranks[use]
        best = round(float(baseline.max()), 3) if len(baseline) else ""
        test.append(
            [
                f"{key}_{style[0]}{len(hits):02}",
                style,
                E - 719.5 + x,
                N + 719.5 - y,
                x,
                y,
                j * 11.25,
                *count,
                int((earlier[0] > 2).sum()),
                int(common[0]),
                n,
                *[
                    round(float(lower(p[:1])[0]), 3) if (p[0] > -100).sum() >= 5 else ""
                    for p in [*gaps, triple]
                ],
                len(xx) - 1,
                int(pick.sum()),
                len(baseline),
                int((baseline > 2).sum()),
                best,
                int((baseline >= ranks[0]).sum()) if common[0] >= 5 else "",
            ]
        )
        if len(hits) == 10:
            break
    water = (a[1] & (d <= 80))[120:1320, 120:1320]
    joint = (a[1] & b[1] & c[1] & (d <= 80))[120:1320, 120:1320]
    return (
        trials,
        test,
        [
            key,
            style,
            int(water.sum()),
            int(joint.sum()),
            len(xx),
            len(scores),
            len(hits),
        ],
    )


def run(img, tile, out, subset=None):
    shots = []
    hits = []
    totals = []
    for v in [v for v in rows(source / "controls.csv") if v["series"] == "2023"] + rows(
        out / "grid.csv"
    ):
        k = v["id"]
        if subset is not None and k not in subset:
            continue
        x, y = int(v["X"]), int(v["Y"])
        seq = [prepare(img / f"{k}-{yr}.jpg", tile, x, y, 1440) for yr in years]
        for wide in (False, True):
            s, h, t = survey(k, x, y, seq, wide)
            shots.extend(s)
            hits.extend(h)
            totals.append(t)
            if not k.startswith("F") or int(k[1:]) % 8 == 0:
                print(t, flush=True)
    save(
        out / "placements.csv",
        ["area", "style", "angle", "starts", "seaward", "valid", "passes"],
        shots,
    )
    save(
        out / "segments.csv",
        [
            "id",
            "style",
            "X",
            "Y",
            "col",
            "row",
            "angle",
            "recent",
            "middle",
            "early",
            "older_pair",
            "visible",
            "common",
            "q_recent",
            "q_middle",
            "q_early",
            "q_all",
            "other",
            "geometry",
            "matched",
            "at_least_five",
            "best",
            "at_least_observed",
        ],
        hits,
    )
    save(
        out / "area.csv",
        ["area", "style", "wet", "joint", "starts", "passes", "kept"],
        totals,
    )
