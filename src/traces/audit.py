"""Check the positions against pre-find soundings and source point clouds."""

import sys, numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
import csv
from giens import load, search, scan, west, north, width
from soundings import read
from retest import band


def records(path):
    return list(csv.DictReader(path.open()))


def offsets(shore, P, folder, dest):
    samples = records(dest / "hollows.csv")
    X, Y = np.array([[float(r["sample_X"]), float(r["sample_Y"])] for r in samples]).T
    ia = np.arange(1350, 2050)
    assert np.all(north - ia == np.arange(6223450, 6222750, -1))
    tree = cKDTree(np.c_[X, Y])
    i, j = np.where(P > 0)
    edges = cKDTree(np.c_[west + j, north - i])
    comparisons = []
    inside = []
    for tag, url, digest, x, y, d in read(folder):
        # Allow all deep-enough soundings in the focus window, even if outside a polygon.
        mask = (
            (y > 6222750)
            & (y <= 6223450)
            & (x >= west)
            & (x < west + width)
            & (np.abs(d - 5) <= 0.5)
        )
        x, y, d = x[mask], y[mask], d[mask]
        off = west + shore[np.rint(north - y).astype(int)] - x
        k = (off >= 30) & (off <= 450)
        x, y, d, off = x[k], y[k], d[k], off[k]
        sep, idx = edges.query(np.c_[x, y])
        for a in np.argsort(sep):
            inside.append(
                [
                    tag,
                    round(x[a], 2),
                    round(y[a], 2),
                    d[a],
                    f"H{P[i[idx[a]], j[idx[a]]]:02d}",
                    round(sep[a], 2),
                ]
            )
        # Slide the same set through every row, wrapping at 700 m. Preserve shore-relative offset.
        for shift in range(700):
            sy = 6223450 - ((6223450 - y + shift) % 700)
            sx = west + shore[np.rint(north - sy).astype(int)] - off
            q, n = tree.query(np.c_[sx, sy])
            l = q.argmin()
            comparisons.append(
                [
                    tag,
                    shift,
                    len(x),
                    samples[n[l]]["patch"],
                    round(q[l], 4),
                    int((q <= 2).sum()),
                    int((q <= 5).sum()),
                    int((q <= 10).sum()),
                ]
            )
    scan.write(
        dest / "shift.csv",
        "survey shift_m points nearest min_dist_m within_2 within_5 within_10",
        comparisons,
    )
    scan.write(
        dest / "edge.csv", "survey X Y LAT_m closest_patch nearest_node_m", inside
    )
    for t in (2, 5, 10):
        minima = np.min(np.array([a[4] for a in comparisons]).reshape(-1, 700), axis=0)
        print(t, minima[0], int((minima[1:] <= t).sum()))
    print("at least as close", int((minima[1:] <= minima[0]).sum()))


def clouds(tiles, new, dest):
    out = []
    rows = records(dest / "crests.csv")
    coast = records(dest / "new/ridges.csv")
    for folder, cases, links in [
        (tiles, rows, ["G002", "G012", "G030", "G033", "G008", "G017"]),
        (new, coast, []),
    ]:
        members = {
            p
            for r in records(dest / "new/pairs.csv")
            for p in (r["first"], r["second"])
        }
        for f in sorted(folder.glob("*_PTS_*.xyz")):
            key = "_".join(f.name.split("_")[2:4])
            if links and key not in ["0954_6223", "0955_6224", "0955_6223"]:
                continue
            a = np.loadtxt(f, encoding="utf-8-sig", usecols=(0, 1, 2))
            for r in cases:
                if links and r["id"] not in links:
                    continue
                if (
                    not links
                    and r["id"] not in members
                    and not r["id"].endswith("-001")
                ):
                    continue
                x, y, t, l = [float(r[k]) for k in ("X", "Y", "angle", "length")]
                if key != f"{int(x // 1000):04d}_{int(np.ceil(y / 1000)):04d}":
                    continue
                points = a[(abs(a[:, 0] - x) < l + 12) & (abs(a[:, 1] - y) < l + 12)]
                out.append([r["id"], f.name, *band(points, x, y, t, l)])
            if key == "0955_6224":
                h = next(
                    r
                    for r in records(dest / "nearest.csv")
                    if r["reference"] == "H12" and r["survey"] == "S199105500"
                )
                x, y = float(h["X"]), float(h["Y"])
                dist = np.hypot(a[:, 0] - x, a[:, 1] - y)
                vals = []
                for r1, r2 in [(0, 4), (4, 8), (8, 12), (12, 15)]:
                    sub = a[(dist >= r1) & (dist < r2), 2]
                    vals.append(
                        [
                            r1,
                            r2,
                            len(sub),
                            *np.percentile(sub, [0, 25, 50, 75, 100]).round(3),
                        ]
                    )
                scan.write(
                    dest / "returns.csv", "from_m to_m n min q25 median q75 max", vals
                )
    scan.write(
        dest / "source.csv",
        "id points n_minus n_axis n_plus minus axis plus above_higher_flank",
        out,
    )


if __name__ == "__main__":
    tiles, folder, dest, old, new = map(Path, sys.argv[1:])
    z, mode, points = load(tiles, folder)
    s, shore, P, cores, out = search(z, mode, points, dest)
    offsets(shore, P, old, dest)
    clouds(tiles, new, dest)
