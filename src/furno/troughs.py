"""Same three-strip test at two scales. Dark photo tones have many causes."""

import cv2 as cv
import numpy as np

from ..survey_tables import rows, save
from .plan import tiles
from .shelf import shifts, water


def field(a, terrain):
    if terrain:
        mask = a[:, :, 0].astype(int) - a[:, :, 2] > 12
        n = 5
    else:
        mask = water(a)
        n = 9
    valid = cv.erode(mask.astype("uint8"), np.ones((n, n), "uint8"))
    mean = cv.blur(a[:, :, 1].astype("float32"), (n, n))
    return np.where(valid, mean, np.nan), int(mask.sum())


def score(img, x, y, angle, r):
    # Five cross-sections along a straight 2r segment, flanks r either side.
    rad = np.deg2rad(angle)
    cs, sn = np.cos(rad), np.sin(rad)
    values = []
    for u in (-1, 0, 1):
        parts = []
        for v in (-1, -0.5, 0, 0.5, 1):
            dx = round(r * (u * cs + v * sn))
            dy = round(r * (u * sn - v * cs))
            parts.append(img[y + dy, x + dx])
        values.append(np.stack(parts))
    a, b, c = values
    return np.minimum(a - b, c - b).mean(axis=0)


def sweep(img, r, step, limit):
    pad = int(1.5 * r + 6)
    y, x = np.mgrid[
        pad : img.shape[0] - pad : step, pad : img.shape[1] - pad : step
    ].reshape(2, -1)
    ok = np.isfinite(img[y, x])
    x, y = x[ok], y[ok]
    num = 0
    result = []
    for angle in range(0, 180, 15):
        s = score(img, x, y, angle, r)
        num += np.isfinite(s).sum()
        keep = np.flatnonzero(s > 0)
        if len(keep):
            order = keep[np.argsort(-s[keep], kind="stable")[:500]]
            result.extend((float(s[i]), int(x[i]), int(y[i]), angle) for i in order)
    best = []
    for sc, i, j, a in sorted(result, reverse=True):
        if all((i - u) ** 2 + (j - v) ** 2 >= (3 * r) ** 2 for u, v, _, _ in best):
            best.append((i, j, a, sc))
            if len(best) == limit:
                break
    return num, best


def run(folder):
    counts = []
    tests = []
    jobs = [(f"T{k}", x, y, [f"t{k}.png"], 4) for k, (x, y) in enumerate(tiles, 1)]
    jobs.extend(
        (
            r["id"],
            int(r["x"]),
            int(r["y"]),
            [f"img/{r['id']}-{yr}.jpg" for yr in (2019, 2016, 2022)],
            0.5,
        )
        for r in rows(folder / "grid.csv")
    )
    jobs.extend(
        (k, x, y, [k + str(yr) + ".jpg" for yr in (2019, 2016, 2022)], 0.4)
        for k, x, y in [("Testa", 741650, 4507350), ("Uluzzo", 751500, 4448550)]
    )
    for name, x0, y0, files, m in jobs:
        terrain = m == 4
        r = 20 if terrain else round(15 / m)
        imgs = [field(cv.imread(str(folder / f)), terrain) for f in files]
        n = len(imgs[0][0])
        num, best = sweep(
            imgs[0][0], r, 6 if terrain else round(4 / m), 8 if terrain else 3
        )
        counts.append([name, m, imgs[0][1], num, len(best)])
        for rank, (x, y, angle, _) in enumerate(best, 1):
            for offset, (i, j) in enumerate(shifts(x, y, 2 * r)):
                if min(i, j, n - 1 - i, n - 1 - j) < 1.5 * r + 5:
                    continue
                vals = [score(a, i, j, angle, r) for a, _ in imgs]
                if terrain:
                    vals += [np.nan, np.nan]
                tests.append(
                    [
                        name,
                        rank,
                        angle,
                        offset,
                        round(x0 + m * (i + 0.5), 2),
                        round(y0 + m * (n - j - 0.5), 2),
                        *[round(float(v), 3) if np.isfinite(v) else "" for v in vals],
                    ]
                )
    save(folder / "sweeps.csv", ["id", "pixel", "blue", "placements", "peaks"], counts)
    save(
        folder / "tests.csv",
        ["id", "rank", "bearing", "shift", "x", "y", "selection", "y2016", "y2022"],
        tests,
    )
    summarize(folder)


def summarize(folder):
    from collections import defaultdict

    groups = defaultdict(list)
    for row in rows(folder / "tests.csv"):
        groups[row["id"], row["rank"]].append(row)
    out = []
    for (k, rank), group in groups.items():
        cols = (
            ["selection"] if k.startswith("T") and k != "Testa" else ["y2016", "y2022"]
        )
        good = [p for p in group if all(p[c] for c in cols)]
        p = group[0]
        assert p["shift"] == "0"
        valid = p in good
        shifts = [p for p in good if p["shift"] != "0"]

        def criterion(q, cols=cols):
            return min(float(q[c]) for c in cols)

        val = criterion(p) if valid else ""
        count = sum(criterion(q) >= val for q in shifts) if valid else ""
        out.append(
            [
                k,
                rank,
                p["x"],
                p["y"],
                p["bearing"],
                p["selection"],
                val,
                len(shifts),
                count,
                int(valid and val > 0 and len(shifts) >= 4 and count == 0),
            ]
        )
    save(
        folder / "checks.csv",
        [
            "id",
            "rank",
            "x",
            "y",
            "bearing",
            "selection",
            "test",
            "controls",
            "ge",
            "pass",
        ],
        out,
    )
