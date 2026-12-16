"""Mainland laser scan with a right-angle and parallel side test and a spatial coverage audit."""

import csv, sys, hashlib, json
from pathlib import Path
from scipy.spatial import cKDTree
import numpy as np, shapely as sh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "relief"))
import scan
from gaps import prior


def pairs(rows):
    if not rows:
        return []
    pts = np.array([r[2:4] for r in rows])
    th = np.radians([r[10] for r in rows])
    v = np.stack((np.cos(th), np.sin(th)), axis=1)
    out = []
    for i, j in sorted(cKDTree(pts).query_pairs(76)):
        a, b = rows[i], rows[j]
        if min(a[6], b[6]) < 9 or abs(a[11] - b[11]) > 0.85:
            continue
        delta = abs((b[10] - a[10] + 90) % 180 - 90)
        u = pts[j] - pts[i]
        li, lj = u @ v[i], u @ v[j]
        if delta <= 5:
            if not 7 <= abs(u[0] * v[i, 1] - u[1] * v[i, 0]) <= 45 or abs(
                li
            ) > 0.36 * min(a[9], b[9]):
                continue
            kind = "parallel"
        elif delta >= 83:
            if max(abs(abs(li) - a[9] / 2), abs(abs(lj) - b[9] / 2)) > 7:
                continue
            kind = "corner"
        else:
            continue
        out.append((round(np.sqrt(a[6] * b[6]), 3), kind, a[1], b[1], round(delta, 2)))
    return sorted(out, reverse=True)


def previous(data):
    geoms = list(prior(data).geometries)
    for r in csv.DictReader((data / "relief/grids.csv").open()):
        x, y = int(r["west"]), int(r["north"])
        geoms.append(sh.box(x - 0.5, y - 999.5, x + 999.5, y + 0.5))
    return sh.STRtree(geoms)


def run(folder, dest):
    dest.mkdir(parents=True, exist_ok=True)
    geo = previous(Path(__file__).resolve().parents[2] / "data")
    meta = []
    rows = []
    for f in sorted(folder.glob("*_MNT_*.asc")):
        if not f.name.startswith(("LITTO3D_FRA_", "L3D-MAR_FRA_")):
            continue
        cache = f.with_suffix(".banks")
        if (
            not cache.exists()
            or json.loads(cache.read_bytes())[0][1]
            != hashlib.sha256(f.read_bytes()).hexdigest()
        ):
            cache.write_text(json.dumps(scan.process(f)))
        m, r = json.loads(cache.read_bytes())
        x, y = m[2:4]
        geom = sh.box(x - 0.5, y - 999.5, x + 999.5, y + 0.5)
        gap = geom.distance(geo.geometries[geo.nearest(geom)])
        if gap < 1:
            continue
        for i, t in enumerate(r):
            t[1] = (
                "_".join(f.stem.split("_")[2:4])
                + "-"
                + f.stem.split("_")[5]
                + f"-{i + 1:03d}"
            )
        rows += r
        meta.append(m + [round(gap, 2)])
    cells = {}
    for m in meta:
        cells.setdefault(tuple(m[2:4]), []).append(m)
    counts = []
    for (x, y), parts in sorted(cells.items()):
        total = parts[0][5]
        if len(parts) > 1:
            mask = np.zeros((1000, 1000), bool)
            for part in parts:
                z = scan.grid(folder / part[0])[2]
                mask |= (z < -2.6) & (z > -15)
            total = int(mask.sum())
        counts.append([x, y, len(parts), total, parts[0][6]])
    scan.write(
        dest / "cells.csv", "west north parts shallow_union prior_distance_m", counts
    )
    assert len({r[1] for r in rows}) == len(rows)
    rows.sort(key=lambda r: -r[6])
    twins = pairs(rows)
    scan.write(
        dest / "grids.csv",
        "file sha256 west north valid shallow prior_distance_m",
        meta,
    )
    scan.write(
        dest / "ridges.csv",
        "file id X Y lon lat score col row length angle z prominence fraction both scatter slope",
        rows,
    )
    scan.write(dest / "pairs.csv", "score type first second difference_deg", twins)
    print(
        "files, cells, nodes, fits, pairs",
        len(meta),
        len(counts),
        sum(c[3] for c in counts),
        len(rows),
        len(twins),
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
