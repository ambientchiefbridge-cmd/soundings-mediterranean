"""Compare multi-date strips within a landing corridor to four parallel corridors."""

import math
from pathlib import Path

import cv2 as cv
import numpy as np

from ..survey_tables import rows, save

cv.setNumThreads(1)
years = ("lidar", "2014-2016", "2011")
bands = (0, -60, 60, -120, 120)
widths = (5, 9, 14)
# 17 samples along a 48 m reach. Look at small course deviations at each end.
off = np.arange(-24, 25, 3)
a, b = np.meshgrid(off, off)
pair = np.abs(a - b) <= 12
start, end = a[pair], b[pair]
n = 17
need = 13


def coordinates(row, along, across):
    x, y, dx, dy = [int(row[k]) for k in ["X", "Y", "dx", "dy"]]
    length = math.hypot(dx, dy)
    return x + (dx * along - dy * across) / length, y + (
        dy * along + dx * across
    ) / length


def raster(path, row, length, extra=None, relaxed=False):
    if extra:
        w, size, cx, cy = (int(extra[k]) for k in ("width", "pixels", "X", "Y"))
    else:
        w, size, cx, cy = 860, 1720, int(row["cx"]), int(row["cy"])
    h = w // 2
    a = cv.imread(str(path))
    if a is None or a.shape != (size, size, 3):
        raise ValueError(path)
    b, g, r = cv.split(
        cv.resize(a, (w, w), interpolation=cv.INTER_AREA).astype("float32")
    )
    wet = (b - r > 11) & (g - r > 4) & (r < 145)
    if relaxed:
        wet = r < 210
    # Exclude source annotation and allow clearance for the smoothing kernel.
    fx, fy = (109, 49) if path.stem.endswith("2014-2016") else (201, 88)
    if extra:
        fx, fy = 66, 29
    wet[h - fy : h + fy, h - fx : h + fx] = False
    clear = cv.erode(np.uint8((g > 4) & (g < 247)), np.ones((9, 9), np.uint8))
    z = cv.GaussianBlur(0.8 * g + 0.2 * b, (9, 9), 1.3)
    across, along = np.mgrid[-160:161, 0 : length + 1]
    x, y = coordinates(row, along, across)
    X = np.float32(x - cx + (h - 0.5))
    Y = np.float32(cy - y + (h - 0.5))
    remap = cv.remap(z, X, Y, cv.INTER_LINEAR)
    good = cv.remap(clear * np.uint8(wet), X, Y, cv.INTER_NEAREST) > 0
    return remap, good


def lattice(length):
    u = np.arange(8, length - 48 - 7, 4)
    t = np.arange(n)
    along = (u[:, None, None] + 3 * t).repeat(len(start), axis=1).reshape(-1, n)
    side = np.rint(start[:, None] + (end - start)[:, None] * (t / 16)).astype(int)
    across = np.tile(side, (len(u), 1)) + 160
    return along, across


def contrast(frame, u, v, w, sign):
    z, good = frame
    gap = np.minimum(sign * (z[v, u] - z[v - w, u]), sign * (z[v, u] - z[v + w, u]))
    return np.where(good[v, u] & good[v - w, u] & good[v + w, u], gap, -np.inf)


def best(g):
    q = np.partition(g, n - need, axis=1)[:, n - need]
    i = int(np.argmax(q))
    return i, q[i], int(np.isfinite(q).sum()), int((q > 2).sum())


def grade(seq, u, v, sign):
    g = [np.concatenate([contrast(m, u, v, w, sign) for w in widths]) for m in seq]
    # Columns follow the identical stations in all three frames.
    joint = np.minimum.reduce(g)
    first, _, nf, pf = best(g[0])
    j, val, nj, pj = best(joint)
    trial = [len(joint), nf, pf, nj, pj]
    fixed_visible = int(np.isfinite(joint[first]).sum()) if nf else 0
    first_pass = int((joint[first] > 2).sum()) if fixed_visible >= need else ""
    first_score = (
        round(float(np.partition(g[0][first], n - need)[n - need]), 3) if nf else ""
    )
    trial.extend([first_score, fixed_visible])

    def detail(i):
        if not (np.isfinite(joint[i]).sum() >= need):
            return [""] * 8
        m = i % len(u)
        return [
            widths[i // len(u)],
            u[m, 0],
            v[m, 0] - 160,
            v[m, -1] - 160,
            *[int((h[i] > 2).sum()) for h in [*g, joint]],
        ]

    return [*trial, first_pass, *detail(j), round(float(val), 3) if nj else ""]


def survey(img, row):
    k = row["id"]
    length = int(math.hypot(int(row["dx"]), int(row["dy"])))
    seq = [raster(Path(img) / f"{k}-{yr}.jpg", row, length) for yr in years]
    u, v = lattice(length)
    results = []
    for band in bands:
        for sign in [1, -1]:
            results.append([k, band, sign, *grade(seq, u, v + band, sign)])
    return results


def run(img, out):
    result = []
    for i, r in enumerate(rows(out / "routes.csv")):
        result.extend(survey(img, r))
        if i % 20 == 0:
            print(i, r["id"], flush=True)
    save(
        out / "scores.csv",
        [
            "id",
            "band",
            "sign",
            "trials",
            "first_visible",
            "first_pass",
            "joint_visible",
            "joint_pass",
            "first_score",
            "fixed_visible",
            "fixed_count",
            "flank",
            "along",
            "side0",
            "side1",
            "latest",
            "middle",
            "early",
            "common",
            "score",
        ],
        result,
    )
