"""Evaluate the exact ring poses against class-40 Corsica source points, split by acquisition day."""

import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from rings import angles, ref, rows, scan
from scipy.spatial import cKDTree


def nearby(f, x, y, r):
    parts = []
    with f.open("rb") as src:
        width = len(src.readline().split())
        assert width in (6, 7)
        src.seek(0)
        while chunk := src.read(8 * 1024 * 1024):
            chunk += src.readline()
            p = np.fromstring(chunk.decode("utf-8-sig"), sep=" ", dtype=float).reshape(
                -1, width
            )
            k = (
                (abs(p[:, 0] - x) < r + 7)
                & (abs(p[:, 1] - y) < r + 7)
                & (p[:, 3] == 40)
            )
            if k.any():
                parts.append(p[k])
    return np.concatenate(parts) if parts else np.empty((0, 7))


def profile(a, p):
    x, y, r = [int(a[key]) for key in ("X", "Y", "radius")]
    targets = np.stack(
        [
            np.array([x + q * np.cos(angles), y + q * np.sin(angles)]).T
            for q in (r - 4, r, r + 4)
        ],
        axis=1,
    )
    # Use the nearest local returns around each unrounded theoretical point.
    days = (p[:, 4] + 1315964782) // 86400
    runs = []
    out = []
    for day in [None, *np.unique(days)]:
        k = p if day is None else p[days == day]
        date = (
            "pooled"
            if day is None
            else datetime.fromtimestamp(day * 86400, UTC).date().isoformat()
        )
        tree = cKDTree(k[:, :2])
        groups = tree.query_ball_point(targets, 1.4)
        contrasts = []
        for i, bins in enumerate(groups):
            counts = [len(b) for b in bins]
            med = [round(float(np.median(k[b, 2])), 3) if len(b) else "" for b in bins]
            rise = ""
            if min(counts) >= 2:
                rise = round(med[1] - max(med[0], med[2]), 3)
                contrasts.append(rise)
            out.append([a["id"], date, i * 10, *counts, *med, rise])
        runs.append(
            [
                a["id"],
                date,
                len(k),
                len(contrasts),
                sum(c > 0.12 for c in contrasts),
                round(float(np.median(contrasts)), 3) if contrasts else "",
            ]
        )
    return runs, out


def run(folder, dest):
    data = []
    rays = []
    for a in rows(ref / "targets.csv"):
        f = folder / a["points"]
        p = nearby(f, *[int(a[key]) for key in ("X", "Y", "radius")])
        rr, qq = profile(a, p)
        data += rr
        rays += qq
        print(rr[0], flush=True)
    scan.write(
        dest / "profiles.csv", "id day local_points usable raised median_m", data
    )
    scan.write(
        dest / "spokes.csv",
        "id day degrees n_inside n_rim n_outside inside rim outside rise",
        rays,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
