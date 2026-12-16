"""Look for circular crests with lower seabed on both sides in nearshore Corsican lidar."""

import hashlib
import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
import shapely as sh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "channels"))
import coasts
from paths import rows

scan = coasts.scan
root = coasts.data
ref = root / "arcs"
radii = (8, 12, 18, 26)
angles = np.arange(36) * np.pi / 18


def prior():
    shapes = list(coasts.coverage(root).geometries)
    for a in rows(root / "channels/new/grids.csv"):
        x, y = int(a["west"]), int(a["north"])
        shapes.append(sh.box(x - 0.5, y - 999.5, x + 999.5, y + 0.5))
    for a in rows(root / "traces/local/members.csv"):
        if a["name"].endswith(".asc"):
            x, y = [int(b) * 1000 for b in a["name"].split("_")[2:4]]
            shapes.append(sh.box(x - 0.5, y - 999.5, x + 999.5, y + 0.5))
    return sh.STRtree(shapes)


def samples(r):
    return [
        np.rint(d * np.stack([-np.sin(angles), np.cos(angles)])).astype(int)
        for d in (r - 4, r, r + 4)
    ]


def count_run(b):
    # Longest contiguous run on a circle, including the seam.
    yes = np.r_[b, b]
    z = np.flatnonzero(~np.r_[False, yes, False])
    return min(len(b), int(np.max(np.diff(z)) - 1))


def surface(z):
    a = cv.GaussianBlur(np.clip(z, -22, 1), (0, 0), 0.9)
    ok = cv.erode(
        ((z > -18) & (z < -0.45)).astype("uint8"),
        np.ones((7, 7), "uint8"),
        borderType=cv.BORDER_CONSTANT,
        borderValue=0,
    )
    return a, ok


def search(z):
    a, ok = surface(z)
    summary = []
    hits = []
    for r in radii:
        mask = cv.erode(
            ok,
            np.ones((2 * (r + 4) + 1,) * 2, "uint8"),
            borderType=cv.BORDER_CONSTANT,
            borderValue=0,
        )
        mask &= (a < -1.5) & (a > -12)
        j, i = np.where(mask[::3, ::3])
        j *= 3
        i *= 3
        steps = samples(r)
        for k in range(0, len(i), 8192):
            y, x = j[k : k + 8192, None], i[k : k + 8192, None]
            inside, rim, outside = [a[y + v, x + u] for v, u in steps]
            delta = rim - np.maximum(inside, outside)
            enough = delta > 0.12
            ns = enough.sum(axis=1)
            for n in np.nonzero(ns >= 16)[0]:
                run = count_run(enough[n])
                if run < 10 and ns[n] < 22:
                    continue
                med = float(np.median(delta[n]))
                hits.append(
                    [
                        int(ns[n]),
                        run,
                        round(med, 3),
                        int(x[n, 0]),
                        int(y[n, 0]),
                        r,
                        round(float(np.median(rim[n])), 3),
                    ]
                )
        summary.append(len(i))
    best = []
    for h in sorted(hits, reverse=True):
        if all(
            (t[3] - h[3]) ** 2 + (t[4] - h[4]) ** 2 > max(h[5], t[5]) ** 2 for t in best
        ):
            best.append(h)
    return summary, best


def tile(f):
    cache = f.with_suffix(".arc")
    digest = hashlib.sha256(f.read_bytes()).hexdigest()
    if cache.exists():
        data = json.loads(cache.read_bytes())
        if data[0] == digest:
            return data
    X, Y, z = scan.grid(f)
    trials, best = search(z)
    data = [digest, X, Y, trials, best]
    cache.write_text(json.dumps(data))
    return data


def run(folder, dest):
    tree = prior()
    cov = []
    hits = []
    parts = {}
    for g in rows(dest / "grids.csv"):
        f = folder / g["file"]
        digest, x, y, trials, best = tile(f)
        assert digest == g["sha256"] and x == int(g["west"]) and y == int(g["north"])
        b = sh.box(x - 0.5, y - 999.5, x + 999.5, y + 0.5)
        gap = b.distance(tree.geometries[tree.nearest(b)])
        if gap <= 0:
            raise ValueError(f"Overlap with earlier work {f}")
        parts.setdefault((x, y), []).append(f)
        cov.append([f.name, round(gap, 1), *trials, len(best)])
        for n, runlen, med, c, j, r, z in best:
            X = x + c
            Y = y - j
            lo, la = scan.to_wgs.transform(X, Y)
            hits.append(
                [n, runlen, med, X, Y, r, z, round(lo, 7), round(la, 7), f.name]
            )
    cells = []
    for (x, y), fs in sorted(parts.items()):
        mask = np.zeros((1000, 1000), dtype=bool)
        for f in fs:
            z = scan.grid(f)[2]
            mask |= (z > -15) & (z < -2.6)
        cells.append([x, y, len(fs), int(mask.sum())])
    hits.sort(reverse=True)
    scan.write(
        dest / "coverage.csv", "file previous_gap_m r8 r12 r18 r26 retained", cov
    )
    scan.write(dest / "cells.csv", "west north parts shallow", cells)
    scan.write(
        dest / "arcs.csv",
        "raised longest_run median_rise X Y radius rim_z lon lat file",
        hits,
    )
    pairs = coasts.search.pairs(
        [
            [t["file"], t["id"]] + [float(u) for u in list(t.values())[2:]]
            for t in rows(dest / "ridges.csv")
        ]
    )
    scan.write(dest / "pairs.csv", "score type first second difference_deg", pairs)
    print(
        "cells, area, trials, arcs, pairs",
        len(cells),
        sum(k[-1] for k in cells),
        sum(sum(k[2:6]) for k in cov),
        len(hits),
        len(pairs),
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
