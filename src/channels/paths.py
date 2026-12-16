"""Require the fitted spur to head towards a mapped dry surface. Recheck the entire 40 m run."""

import csv
import sys
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from coasts import scan


def rows(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


@lru_cache(maxsize=10)
def read(f):
    return scan.grid(f)[2]


def window(by, folder, x, y, h):
    z = np.full((2 * h + 1, 2 * h + 1), -99999.0, np.float32)
    for (a, b), f in by.items():
        if x + h < a or x - h >= a + 1000 or y + h <= b - 1000 or y - h > b:
            continue
        v = read(folder / f)
        i, j = max(0, y + h - b), max(0, a - x + h)
        r, c = max(0, b - y - h), max(0, x - h - a)
        section = v[r : r + len(z) - i, c : c + len(z) - j]
        z[i : i + len(section), j : j + section.shape[1]] = section
    return z


def gridmap(dest):
    rr = rows(dest / "grids.csv")
    by = {(int(r["west"]), int(r["north"])): r["file"] for r in rr}
    assert len(by) == len(rr)
    return by


def run(folder, dest):
    by = gridmap(dest)
    out = []
    allr = []
    for row in rows(dest / "platforms.csv"):
        if int(row["supported"]) < 14:
            continue
        X, Y, r = [int(row[k]) for k in ("X", "Y", "radius")]
        z = window(by, folder, X, Y, 180)
        a = cv.GaussianBlur(np.clip(z, -25, 1), (0, 0), 1.8)
        ok = cv.erode(
            ((z > -25) & (z < -0.2)).astype("uint8"), np.ones((11, 11), "uint8")
        )
        land = cv.medianBlur(z, 5) >= 0
        i, j = np.nonzero(land)
        close = round(float(np.hypot(i - 180, j - 180).min()), 1) if len(i) else ""
        tests = []
        for angle in range(0, 360, 5):
            t = np.deg2rad(angle)

            def at(d, w, t=t):
                return np.rint(180 - d * np.sin(t) - w * np.cos(t)).astype(
                    int
                ), np.rint(180 + d * np.cos(t) - w * np.sin(t)).astype(int)

            k = at(r + np.arange(4, 41, 2)[:, None], np.array([-8, -6, -1, 0, 1, 6, 8]))
            zf = a[k]
            lift = zf[:, 2:5].mean(axis=1) - np.maximum(
                zf[:, :2].mean(axis=1), zf[:, 5:].mean(axis=1)
            )
            mask = ok[k].all(axis=1)
            n = int(((lift > 0.12) & mask).sum())
            if n < 14:
                continue
            d = np.arange(41, 111)[:, None]
            L = at(r + d, np.arange(-6, 7))
            hit = np.any(land[L], axis=1)
            known = (z[L] > -25).all(axis=1)
            end = int(np.flatnonzero(hit)[0] + 41) if hit.any() else ""
            tested = int(known[: end - 40].all()) if end else int(known.all())
            med = round(float(np.median(lift[mask])), 3)
            tests.append((angle, n, med, end, tested))
            allr.append([X, Y, r, angle, n, med, end, tested])
        connected = [v for v in tests if v[3] and v[4]]
        out.append(
            [
                X,
                Y,
                r,
                row["supported"],
                len(tests),
                close,
                sum(t[4] for t in tests),
                len(connected),
                min((v[3] for v in connected), default=""),
            ]
        )
    scan.write(
        dest / "directions.csv",
        "X Y radius angle supported median_m distance_to_dry_from_rim complete",
        allr,
    )
    scan.write(
        dest / "links.csv",
        "X Y radius first_pass_support rechecked_directions nearest_dry_m complete_directions dry_directions shortest_from_rim",
        out,
    )
    print(
        "tested, rechecked, complete, dry",
        len(out),
        sum(t[4] > 0 for t in out),
        sum(t[6] > 0 for t in out),
        sum(t[7] > 0 for t in out),
    )
    print([t[:3] for t in out if t[7] > 0][:15])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
