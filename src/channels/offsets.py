"""Compare the first 40 m with nearby parallel lines using underlying points."""

import sys
from pathlib import Path

import numpy as np
from paths import rows, scan


def run(folder, dest):
    results = []
    for r in rows(dest / "follow.csv"):
        points = np.loadtxt(
            folder / r["points"], encoding="utf-8-sig", usecols=(0, 1, 2)
        )
        a = np.deg2rad(int(r["bearing"]))
        c, s = np.cos(a), np.sin(a)
        dx = points[:, 0] - int(r["X"])
        dy = points[:, 1] - int(r["Y"])
        u = dx * c + dy * s - int(r["radius"])
        v = dy * c - dx * s
        keep = (abs(v) < 70) & (u > 1) & (u < 43)
        u, v, z = u[keep], v[keep], points[keep, 2]
        for offset in sorted([0] + [i * j for i in range(18, 61, 6) for j in (-1, 1)]):
            values = []
            for d in range(4, 41, 4):
                bands = [
                    z[(abs(u - d) < 2) & (abs(v - offset - w) <= 1.75)]
                    for w in (-7, 0, 7)
                ]
                if min(map(len, bands)) < 2:
                    continue
                m = [round(float(np.median(b)), 3) for b in bands]
                if max(m) >= -0.2:
                    continue
                values.append(round(m[1] - max(m[0], m[2]), 3))
            n = len(values)
            hits = sum(t > 0.12 for t in values)
            results.append(
                [
                    r["id"],
                    offset,
                    n,
                    hits,
                    round(hits / n, 4) if n else "",
                    round(float(np.median(values)), 3) if n else "",
                    int(n >= 8),
                ]
            )
    scan.write(
        dest / "offsets.csv",
        "id offset_m measured raised fraction median_m adequate",
        results,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
