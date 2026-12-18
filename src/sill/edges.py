"""Rank short shadow edges on exposed surfaces. No archaeological labels are used."""

import math
from concurrent.futures import ThreadPoolExecutor

import cv2 as cv
import numpy as np

from ..survey_tables import rows, save
from .plan import root

cv.setNumThreads(1)


def load(folder, k):
    f = folder / "img"
    return tuple(cv.imread(str(f / f"{k}-{y}.jpg")) for y in ["2023", "2014"])


def zones(img, relief):
    _n, labels, stats, _ = cv.connectedComponentsWithStats(
        np.uint8(relief[:, :, 1] >= 249)
    )
    ocean = stats[:, cv.CC_STAT_AREA] >= 400
    ocean[0] = False
    offshore = cv.resize(
        np.uint8(ocean[labels]), (1600, 1600), interpolation=cv.INTER_NEAREST
    )
    b, v, r = cv.split(img.astype(np.int16))
    blue = (v > r + 4) & (b > r + 8) & (r < 154)
    # Remove the white sea beyond the terrain model and a shore margin.
    land = cv.erode(1 - offshore, np.ones((21, 21), "uint8"))
    sea = cv.erode(np.uint8((offshore == 1) & blue), np.ones((13, 13), "uint8"))
    return [land, sea]


def segments(im):
    # Split visible long boundaries, retaining shorter traces as hypotheses.
    d = cv.createLineSegmentDetector(cv.LSD_REFINE_STD)
    ls = d.detect(im)[0]
    if ls is None:
        return np.empty((0, 4))
    a, b, c, e = ls.reshape(-1, 4).astype("float64").T
    dx, dy = c - a, e - b
    length = np.hypot(dx, dy) / 4
    sel = length >= 3
    n = np.ceil(length[sel] / 10).astype(int)
    k = np.repeat(np.where(sel)[0], n)
    f = (np.arange(len(k)) + 0.5 - np.repeat(n.cumsum() - n, n)) / np.repeat(n, n)
    return np.column_stack(
        (
            a[k] + dx[k] * f,
            b[k] + dy[k] * f,
            np.arctan2(-dy[k], dx[k]) % np.pi,
            length[k] / np.repeat(n, n),
        )
    )


def profiles(z):
    # 17 samples over 6 m. Positive transverse offsets point to the left.
    x, y, t, _L = z.T
    c, s = np.cos(t)[:, None, None], np.sin(t)[:, None, None]
    u = np.linspace(-3, 3, 17)[None, :, None]
    v = np.array([-2, -1, -0.4, 0, 0.4, 1, 2])[None, None, :]
    X = x[:, None, None] + 4 * (u * c - v * s)
    Y = y[:, None, None] - 4 * (u * s + v * c)
    return np.float32(X.reshape(-1, 7)), np.float32(Y.reshape(-1, 7))


def sample(a, mesh):
    return (
        cv.remap(a, *mesh, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
        .reshape(-1, 17, 7)
        .astype("float32")
    )


def grade(a, mask, h, sea):
    if not len(h):
        return np.array([]), np.array([], bool)
    mesh = profiles(h)
    v = sample(a, mesh)
    ok = sample(mask, mesh)[:, :, 3].sum(axis=1) >= 15
    # Prefer continuous directed steps. Reward a shadow which returns to a lighter level.
    contrast = v[:, :, 2] - v[:, :, 4]
    sign = np.where(contrast.mean(axis=1) > 0, 1, -1)[:, None]
    step = contrast * sign
    far = np.where(sign > 0, v[:, :, 6], v[:, :, 0])
    ridge = far - np.minimum(v[:, :, 2], v[:, :, 4])
    support = np.minimum(step, ridge)
    clip = 32 if sea else 72
    score = (
        np.clip(step, 0, clip).mean(1) * 0.45 + np.clip(support, 0, clip).mean(1) * 0.55
    )
    return score, ok


def thin(h, score, good, limit=10):
    kept = []
    for j in np.argsort(-score, kind="stable"):
        if not good[j]:
            continue
        if any(math.dist(h[j, :2], h[m, :2]) < 40 for m in kept):
            continue
        kept.append(j)
        if len(kept) == limit:
            break
    return kept


def evaluate(folder, r, *, advance=None):
    k = r["id"]
    im, relief = load(folder, k)
    masks = zones(im, relief)
    g = cv.GaussianBlur(im[:, :, 1], (5, 5), 0.85)
    angle = math.radians(float(r["angle"]))
    c, s = math.cos(angle), math.sin(angle)
    tally = []
    lines = []
    for mode, mask in zip(("land", "sea"), masks, strict=True):
        sea = mode == "sea"
        if sea and advance is not None:
            continue
        a = cv.createCLAHE(3, (24, 24)).apply(g) if sea else g
        h = segments(a)
        x = (h[:, 0] - 799.5) / 4
        y = (799.5 - h[:, 1]) / 4
        for role, shift in [("head", 0), ("offset", 132 if sea else -132)]:
            if advance is not None:
                shift += advance
            use = (x - shift * c) ** 2 + (y - shift * s) ** 2 <= 66**2
            part = h[use]
            score, good = grade(g, mask, part, sea)
            kept = thin(part, score, good)
            tally.append([k, mode, role, len(part), int(good.sum()), len(kept)])
            for n, j in enumerate(kept, 1):
                a1, b, t, length = part[j]
                lines.append(
                    [
                        k,
                        mode,
                        role,
                        n,
                        *[
                            round(float(v), 3)
                            for v in (
                                (a1 - 799.5) / 4,
                                (799.5 - b) / 4,
                                math.degrees(t),
                                length,
                                score[j],
                            )
                        ],
                    ]
                )
    return tally, lines


def process(folder, r):
    cnt, ls = evaluate(folder, r)
    k = r["id"]
    shade = cv.imread(str(folder / "img" / f"{k}-2014.jpg"), 0)
    center = shade[390:410, 390:410].mean()
    return cnt, ls, [k, round(float(center), 4), int(center >= 249)]


def run(folder, out):
    counts = []
    results = []
    centres = []
    sites = rows(root / "data/wake/heads.csv") + rows(out / "heads.csv")
    with ThreadPoolExecutor(3) as ex:
        for cnt, ls, centre in ex.map(lambda r: process(folder, r), sites):
            counts.extend(cnt)
            results.extend(ls)
            centres.append(centre)
    save(out / "centres.csv", ["id", "shade", "blank"], centres)
    save(
        out / "tested.csv", ["id", "mode", "role", "proposed", "usable", "kept"], counts
    )
    save(
        out / "edges.csv",
        ["id", "mode", "role", "rank", "east", "north", "angle", "length", "score"],
        results,
    )
