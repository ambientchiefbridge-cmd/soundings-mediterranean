"""Dense two-metre pass with a cheap first test and a full paired profile retest."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from controls import score, write
from images import rows


def coarse(z, X, Y, t):
    a = np.radians(t)
    u = np.arange(-20, 21, 4)
    d = np.array([-16, -6, 0, 6, 16])[:, None]
    # The coordinates are integer multiples of two metres. Round the stencil to pixels.
    offset = np.rint(2.5 * (u * np.cos(a) - d * np.sin(a)) - 0.4999).astype(
        int
    ) + 2000 * np.rint(2.5 * (u * np.sin(a) + d * np.cos(a)) - 0.4999).astype(int)
    loc = 1000 + X * 5 // 2 + 2000 * (1000 - Y * 5 // 2)
    c = z.ravel()
    keep = []
    for k in range(0, len(X), 10000):
        a1, p, m, q, b1 = c[loc[None, k : k + 10000, None] + offset[:, None, :]]
        keep.extend(
            k
            + np.flatnonzero(
                ((np.minimum(a1, m) - p > 4) & (np.minimum(b1, m) - q > 4)).sum(axis=1)
                >= 6
            )
        )
    return np.asarray(keep, dtype=int)


def run(cache, out):
    results = []
    marks = []
    jitter = []
    for row in rows("frames"):
        k = row["id"]
        a, b = [cv.imread(str(cache / f"{k}-{s}.jpg")) for s in ("coast", "19")]
        green = [
            cv.GaussianBlur(im[:, :, 1].astype("float32"), (0, 0), 0.55 / 0.4)
            for im in [a, b]
        ]
        x, y = np.meshgrid(np.arange(-360, 361, 2), np.arange(-360, 361, 2))
        ok = (abs(x) > 90) | (abs(y) > 50)
        p = a[(1000 - 2.5 * y).astype(int), (1000 + 2.5 * x).astype(int)].astype(float)
        ok &= (
            (p[:, :, 0] - p[:, :, 2] > 7)
            & (p[:, :, 1] - p[:, :, 2] > 5)
            & (p[:, :, 2] < 150)
            & (p[:, :, 1] > 25)
        )
        x = x[ok]
        y = y[ok]
        passed = 0
        dual = 0
        best = -1e6
        near = 0
        for t in np.arange(12) * 15 + 63.5:
            use = coarse(green[0], x, y, t)
            passed += len(use)
            if not len(use):
                continue
            v, w = [score(g, x[use] + 547600, y[use] + 4331600, t) for g in green]
            q = np.minimum(v, w)
            for j in np.flatnonzero(q > 0):
                i = use[j]
                X = int(row["X"]) + x[i]
                Y = int(row["Y"]) + y[i]
                target = int((X - 547702) ** 2 + (Y - 4331780) ** 2 < 40**2)
                marks.append(
                    [k, X, Y, t, round(float(v[j]), 3), round(float(w[j]), 3), target]
                )
                near += target
                dual += 1 - target
                if not target:
                    best = max(best, float(q[j]))
        results.append(
            [k, len(x), len(x) * 12, passed, near, dual, round(best, 3) if dual else ""]
        )
        if k == "S30":
            dx, dy = np.meshgrid(np.arange(-8, 9), np.arange(-8, 9))
            for t in (63.5,):
                vals = [
                    score(g, dx.ravel() + 547702, dy.ravel() + 4331780, t)
                    for g in green
                ]
                for xx, yy, va, vb in zip(dx.ravel(), dy.ravel(), *vals):
                    jitter.append([xx, yy, round(float(va), 3), round(float(vb), 3)])
        print(results[-1], flush=True)
    write(
        out,
        "dense",
        "id centres trials prefilter near_positive other_positive other_best",
        results,
    )
    write(out, "positive", "id X Y angle coast older near", marks)
    write(out, "jitter", "east north coast older", jitter)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
