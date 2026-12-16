"""Check the northern ring against surrounding bathymetry and Posidonia mapping."""

import sys
from pathlib import Path

import numpy as np
import shapely as sh
from rings import angles, ref, rows, samples, scan, surface

# rings adds the earlier survey modules to the import path.
# isort: split
from paths import window


def run(folder, habitat, dest):
    q = next(r for r in rows(ref / "targets.csv") if r["id"] == "B")
    x, y = int(q["X"]), int(q["Y"])
    h = 75
    name = q["points"].replace("_PTS_", "_MNT_").replace(".xyz", ".asc")
    z = window({(1217000, 6199000): name}, folder, x, y, h)
    assert (z > -30).all()
    f = habitat / next(
        r["name"] for r in rows(ref / "habitat_queries.csv") if r["id"] == "B"
    )
    g = sh.from_geojson(f.read_bytes())
    geom = sh.clip_by_rect(g, x - h - 1, y - h - 1, x + h + 1, y + h + 1)
    if not geom.is_valid:
        geom = sh.make_valid(geom)
    sh.prepare(geom)
    Y, X = np.mgrid[-h : h + 1, -h : h + 1]
    grass = sh.contains_xy(geom, X + x, y - Y)
    distance = np.hypot(X, Y)

    def metrics(use):
        return [
            int(use.sum()),
            round(float(np.median(z[use])), 3),
            round(float(grass[use].mean()), 4),
        ]

    out = []
    for r in range(0, 51, 2):
        out.append([r, *metrics((distance >= r - 1) & (distance < r + 1))])
    scan.write(dest / "radial.csv", "radius_m nodes median_z fraction_mapped", out)
    # Compare against other centres on a fixed 3 m lattice in the same local square.
    a, ok = surface(z)
    out = []
    for dx in range(-54, 55, 3):
        for dy in range(-54, 55, 3):
            if 0 < np.hypot(dx, dy) < 16:
                continue
            j, i = h - dy, h + dx
            if not ok[j - 12 : j + 13, i - 12 : i + 13].all():
                continue
            k = [(j + b, i + c) for b, c in samples(8)]
            inner, rim, outer = [a[t] for t in k]
            values = rim - np.maximum(inner, outer)
            out.append(
                [
                    dx,
                    dy,
                    int(grass[j, i]),
                    round(float(grass[k[1]].mean()), 4),
                    int((values > 0.12).sum()),
                    round(float(np.median(values)), 3),
                ]
            )
    scan.write(
        dest / "offsets.csv",
        "east north mapped_centre fraction_rim raised median_rise",
        out,
    )
    print(
        "region",
        len(out),
        "gaps",
        sum(t[2] == 0 and t[3] >= 0.75 for t in out),
        "strongest",
        sorted(out, key=lambda t: -t[4])[:4],
    )
    # Look for a longer enclosing ring beyond the fitted 8 m radius.
    table = []
    for i, t in enumerate(angles):
        k = (
            np.rint(h - np.sin(t) * np.arange(4, 26)).astype(int),
            np.rint(h + np.cos(t) * np.arange(4, 26)).astype(int),
        )
        ray = a[k]
        table.append(
            [
                10 * i,
                *[round(float(ray[m - 4]), 3) for m in (4, 8, 12, 16, 20, 24)],
                int(grass[k][4]),
                int(ray[4] > 0.12 + max(ray[0], ray[8])),
                int(ray[4] > 0.12 + max(ray[0], ray[8], ray[12], ray[16], ray[20])),
            ]
        )
    scan.write(
        dest / "surroundings.csv",
        "degrees z4 z8 z12 z16 z20 z24 grass8 raised raised_to_24",
        table,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
