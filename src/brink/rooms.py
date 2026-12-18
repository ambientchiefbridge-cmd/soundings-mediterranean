"""Score a four-sided footprint without requiring intact corners."""

from concurrent.futures import ThreadPoolExecutor

import cv2 as cv
import numpy as np

from ..sill.edges import segments
from ..survey_tables import rows, save

cv.setNumThreads(1)


def zones(im):
    b, g, r = cv.split(cv.GaussianBlur(im, (9, 9), 2).astype(np.int16))
    blue = np.uint8((b > r + 12) & (g > r + 6) & (r < 156))
    _, lab, stats, _ = cv.connectedComponentsWithStats(
        cv.morphologyEx(blue, cv.MORPH_CLOSE, np.ones((9, 9), "uint8"))
    )
    ocean = stats[:, cv.CC_STAT_AREA] > 32000
    ocean[0] = False
    wet = np.uint8(ocean[lab] & blue.astype(bool))
    # Include dry shore within 65 m of likely water. Exclude white and black seams.
    land = (
        (cv.distanceTransform(1 - wet, cv.DIST_L2, 3) < 260)
        & (r > b + 1)
        & (r < 244)
        & (r > 36)
    )
    return np.stack((wet, np.uint8(land)))


def hypotheses(h):
    # Seed from either side of a detected edge. Grid coordinates are pixel centres.
    S = np.tile(np.array([-8, -6, -4, 4, 6, 8]), len(h))
    u, v, t = np.repeat(h[:, :3], 6, axis=0).T
    return np.stack(
        (u + 2 * S * np.sin(t), v + 2 * S * np.cos(t), t, np.abs(S)), axis=1
    )


def mesh(h):
    # Four central 64% spans with a half-metre probe to either side.
    x, y, t, L = h.T
    t = t[:, None, None, None] + np.arange(4)[None, :, None, None] * (np.pi / 2)
    q = L[:, None, None, None]
    u = q * np.linspace(-0.32, 0.32, 11)[None, None, :, None]
    v = q / 2 + np.array([-0.5, 0, 0.5])[None, None, None, :]
    X = x[:, None, None, None] + 4 * (u * np.cos(t) + v * np.sin(t))
    Y = y[:, None, None, None] + 4 * (-u * np.sin(t) + v * np.cos(t))
    return tuple(np.float32(i.reshape(len(h), 132)) for i in (X, Y))


def at(a, m):
    return (
        cv.remap(a, *m, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
        .reshape(-1, 4, 11, 3)
        .astype(np.float32)
    )


def score(a, m):
    I, C, O = at(a, m).transpose(3, 0, 1, 2)
    # A consistent step, or a bright or dark narrow band. Robust to isolated glint.
    z = np.stack([I - O, C - I, C - O])
    s = np.max(np.abs(np.clip(z, -45, 45).mean(3)), axis=0)
    s.sort(axis=1)
    return 0.45 * s[:, 0] + 0.35 * s[:, 1] + 0.20 * s[:, 2]


def top(h, s, ok):
    kept = []
    for i in np.argsort(-s, kind="stable"):
        if not ok[i] or any(np.linalg.norm(h[i, :2] - h[j, :2]) < 48 for j in kept):
            continue
        kept.append(i)
        if len(kept) == 5:
            break
    return kept


def screen(folder, k):
    im = cv.imread(str(folder / "img" / (k + ".jpg")))
    masks = zones(im)
    g = cv.GaussianBlur(im[:, :, 1], (5, 5), 0.9)
    seed = segments(g)
    h = hypotheses(seed)
    h = h[np.all((h[:, :2] >= 82) & (h[:, :2] < 1518), axis=1)]
    array = []
    for j in range(0, len(h), 4000):
        m = mesh(h[j : j + 4000])
        array.append(
            np.column_stack(
                (
                    score(g, m),
                    *[
                        np.min(at(mask, m)[:, :, :, 1].sum(2), axis=1) >= 9
                        for mask in masks
                    ],
                )
            )
        )
    a = np.vstack(array) if array else np.zeros((0, 3))
    out = []
    for col, role in enumerate(["sea", "land"]):
        s = a[:, 0]
        ok = a[:, col + 1].astype(bool)
        keep = top(h, s, ok)
        for rank, i in enumerate(keep, 1):
            x, y, t, size = h[i]
            out.append(
                [
                    k,
                    role,
                    rank,
                    round((x + 0.5) / 4, 3),
                    round(400 - (y + 0.5) / 4, 3),
                    round(np.degrees(t) % 90, 3),
                    int(size),
                    round(float(s[i]), 3),
                ]
            )
    return [
        k,
        len(seed),
        len(h),
        *[int(v) for v in a[:, 1:].sum(0)],
        *[int(v.sum()) for v in masks],
    ], out


def search(folder):
    keys = [r["id"] for r in rows(folder / "grid.csv") if r["fresh"] == "1"]
    with ThreadPoolExecutor(3) as pool:
        counts, marks = zip(*pool.map(lambda k: screen(folder, k), keys))
    save(
        folder / "counts.csv",
        ["id", "segments", "proposals", "sea", "land", "blue_px", "shore_px"],
        counts,
    )
    save(
        folder / "marks.csv",
        ["id", "zone", "rank", "east", "north", "angle", "size", "score"],
        [r for block in marks for r in block],
    )
