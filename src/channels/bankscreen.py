"""Look for raised, reasonably level submerged platforms with a narrow connecting ridge."""

import csv
import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from coasts import scan


def rays(z, x, y, r):
    # A 40 m traverse starting at the rim in each of 72 directions.
    t = np.deg2rad(np.arange(0, 360, 5, dtype=np.float32))[:, None, None]
    s = np.arange(4, 41, 2, dtype=np.float32)[None, :, None] + r
    b = np.array([-8, -6, -1, 0, 1, 6, 8], np.float32)[None, None, :]
    xx = np.rint(x + np.cos(t) * s - np.sin(t) * b).astype(int)
    yy = np.rint(y - np.sin(t) * s - np.cos(t) * b).astype(int)
    valid = (xx >= 0) & (yy >= 0) & (xx < 1000) & (yy < 1000)
    zz = z[yy.clip(0, 999), xx.clip(0, 999)]
    valid &= (zz < -0.2) & (zz > -15)
    d = zz[:, :, 2:5].mean(axis=2) - np.maximum(
        zz[:, :, :2].mean(axis=2), zz[:, :, 5:].mean(axis=2)
    )
    d[~np.all(valid, axis=2)] = -99.0
    support = (d > 0.12).sum(axis=1)
    med = np.median(d, axis=1)
    i = np.lexsort((med, support))[-1]
    return [
        int(i) * 5,
        int(support[i]),
        round(float(med[i]), 3) if med[i] > -90 else "",
        int((support >= 14).sum()),
    ]


def detect(f):
    X, Y, z = scan.grid(f)
    # On a stagger-free 5 m grid, require a submerged centre and full circle of valid heights.
    a = cv.GaussianBlur(np.clip(z, -25, 1), (0, 0), 1.8)
    valid = cv.erode(
        ((z > -25) & (z < -0.2)).astype("uint8"), np.ones((11, 11), "uint8")
    )
    line = []
    for r in [20, 35, 55]:
        y, x = np.nonzero(valid[::5, ::5])
        y *= 5
        x *= 5
        m = int(1.5 * r) + 5
        ok = (
            (x >= m)
            & (x < 1000 - m)
            & (y >= m)
            & (y < 1000 - m)
            & (a[y, x] < -1.2)
            & (a[y, x] > -10)
        )
        x, y = x[ok], y[ok]
        t = np.arange(24) * np.pi / 12

        def ring(radius, x=x, y=y, t=t, r=r):
            dx, dy = np.rint(np.array([np.cos(t), -np.sin(t)]) * r * radius).astype(int)
            return y[:, None] + dy, x[:, None] + dx

        if not len(x):
            line.append([r, 0, []])
            continue
        ids = [ring(o) for o in (0.3, 0.7, 1.18, 1.5)]
        ok = np.logical_and.reduce([valid[k].all(axis=1) for k in ids])
        p, q, g, h = [a[k][ok] for k in ids]
        x, y = x[ok], y[ok]
        lift = q - 0.5 * (g + h)
        k = ((lift > 0.22).sum(axis=1) >= 18) & (
            np.abs(np.median(p, axis=1) - a[y, x]) < 0.35
        )
        found = []
        for i in np.flatnonzero(k):
            centre = np.r_[p[i], q[i]]
            flat = np.std(centre)
            rise = np.median(lift[i])
            if flat > 0.55 or rise < 0.32:
                continue
            score = rise / (flat + 0.15)
            found.append(
                [
                    round(float(score), 3),
                    int(X + x[i]),
                    int(Y - y[i]),
                    r,
                    round(float(a[y[i], x[i]]), 2),
                    round(float(flat), 3),
                    round(float(rise), 3),
                    int((lift[i] > 0.22).sum()),
                ]
            )
        line.append([r, len(x), found])
    out = []
    for row in sorted([v for _, _, rows in line for v in rows], reverse=True):
        if any(np.hypot(row[1] - o[1], row[2] - o[2]) < max(row[3], o[3]) for o in out):
            continue
        x, y = row[1] - X, Y - row[2]
        ll = scan.to_wgs.transform(row[1], row[2])
        out.append(row + rays(a, x, y, row[3]) + [round(v, 7) for v in ll] + [f.name])
    return [[r, n, len(v)] for r, n, v in line], out


def run(folder, dest):
    allrows = []
    s = []
    for t in csv.DictReader((dest / "grids.csv").open()):
        f = folder / t["file"]
        cache = f.with_suffix(".circles")
        if not cache.exists():
            cache.write_text(json.dumps(detect(f)))
        nr, rr = json.loads(cache.read_bytes())
        s.extend([[f.name, *v] for v in nr])
        allrows.extend(rr)
    ranked = sorted(allrows, key=lambda t: (-t[9], -t[0], t[1]))
    scan.write(dest / "radial.csv", "file radius centres accepted", s)
    scan.write(
        dest / "platforms.csv",
        "score X Y radius z dispersion rise spokes angle supported median_m directions lon lat file",
        ranked,
    )
    print(
        len(s),
        sum(t[2] for t in s),
        len(ranked),
        len([r for r in ranked if r[9] >= 14]),
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
