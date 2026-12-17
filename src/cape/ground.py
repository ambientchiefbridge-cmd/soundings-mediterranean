"""Model local relief, shoreline offsets and the ambiguity of a catalogue fix."""

import json
import sys
import zipfile
from pathlib import Path

import numpy as np
from pyproj import Transformer
from shapely.geometry import Point, box, shape
from shapely.ops import nearest_points, unary_union

from strip import base, rows, save

sys.path.insert(0, str(base / "src/straits"))
import bearings as b


def read(p):
    with zipfile.ZipFile(p) as z, z.open(z.namelist()[0]) as f:
        h = dict(f.readline().decode().split() for _ in range(6))
        assert float(h["CELLSIZE"]) == 1
        a = np.loadtxt(f, dtype="float32")
        a[a == float(h["NODATA_VALUE"])] = np.nan
        return int(float(h["XLLCENTER"])), int(float(h["YLLCENTER"])), a[::-1]


def ground(cache, out):
    def query(z, k):
        return json.loads(next(cache.glob(z + "-" + k + "*.json")).read_bytes())[
            "features"
        ]

    coast = unary_union(
        [shape(q["geometry"]) for z in ["ferrato", "south"] for q in query(z, "dbgt")]
    )
    named = unary_union(
        [
            shape(q["geometry"])
            for q in query("ferrato", "dbgt")
            if q["properties"]["nome"] == "CALA SA FIGU"
        ]
    )
    names = {
        q["properties"]["toponimo"]: shape(q["geometry"]).centroid
        for z in ["ferrato", "south"]
        for q in query(z, "toponimi")
    }
    proj = Transformer.from_crs(4326, 7791, always_xy=True)
    fix = Point(*proj.transform(9 + 37 / 60, 39 + 17 / 60))
    fig = names["Cala sa Figu"]
    pts = [
        ("Parker_228", fix),
        ("Figu_label", fig),
        ("Portu_Pirastu_label", names["Portu Pirastu"]),
        ("cape_label", names["Capo Ferrato"]),
    ]
    for r in rows(out / "rings.csv"):
        if r["id"].startswith("C"):
            pts.append((r["id"], Point(float(r["X"]), float(r["Y"]))))
    grid = np.full((6501, 4801), np.nan, np.float32)
    for q in rows(out / "lidar.csv"):
        if q["zone"] != "ferrato":
            continue
        x, y, a = read(cache / (q["tile"] + "-dtm.zip"))
        x -= 550600
        y -= 4349700
        i, j = max(0, -x), max(0, -y)
        dest = grid[y + j : y + a.shape[0], x + i : x + a.shape[1]]
        src = a[j : j + len(dest), i : i + dest.shape[1]]
        dest[np.isnan(dest)] = src[np.isnan(dest)]
    pre = [
        shape(q["geometry"])
        for q in query("ferrato", "benipaesaggistici")
        if q["properties"]["cronologia"] in ("neolitico", "prenuragico", "nuragico")
    ]
    v = []
    for k, p in pts:
        shore = nearest_points(p, coast)[1]
        x, y = round(p.x) - 550600, round(p.y) - 4349700
        z = grid[y, x] if 0 <= x < 4801 and 0 <= y < 6501 else np.nan
        v.append(
            [
                k,
                *[
                    round(t, 2)
                    for t in (
                        p.x,
                        p.y,
                        shore.x,
                        shore.y,
                        p.distance(shore),
                        p.distance(named),
                        p.distance(fix),
                        p.distance(fig),
                        min(p.distance(u) for u in pre),
                    )
                ],
                round(float(z), 2) if np.isfinite(z) else "",
            ]
        )
    save(
        out / "shore.csv",
        [
            "id",
            "X",
            "Y",
            "nearest_X",
            "nearest_Y",
            "shore_m",
            "named_figu_shore_m",
            "fix_m",
            "figu_label_m",
            "nearest_prehistoric_record_m",
            "land_grid_m",
        ],
        v,
    )
    west, south, east, north = proj.transform_bounds(
        9 + 36.5 / 60, 39 + 16.5 / 60, 9 + 37.5 / 60, 39 + 17.5 / 60
    )
    cell = box(west, south, east, north)
    save(
        out / "rounding.csv",
        [
            "xmin",
            "ymin",
            "xmax",
            "ymax",
            "shore_m",
            "figu_label_m",
            "named_figu_shore_m",
        ],
        [
            [
                round(t, 2)
                for t in (
                    west,
                    south,
                    east,
                    north,
                    cell.distance(coast),
                    cell.distance(fig),
                    cell.distance(named),
                )
            ]
        ],
    )


def hill(cache, out):
    """Fit compact mounds to the two grids without using the offshore peaks."""
    positions = {"record": [b.acqua, b.lu]}
    results = []
    for kind in ["dtm", "dsm"]:
        x0, y0, h = read(cache / f"458110_22-{kind}.zip")
        for radius in (4, 6, 8, 10):
            key = kind + str(radius)
            pos = []
            for name, mark in [("Acqua", b.acqua), ("Carru", b.lu)]:
                y, x = np.mgrid[-18:19, -18:19]
                d = np.hypot(x, y)
                core = d <= radius * 0.65
                skirt = (d >= radius * 1.2) & (d <= radius * 1.65)
                X, Y = np.rint(mark).astype(int)

                def vals(
                    i, j, h=h, X=X, x=x, x0=x0, Y=Y, y=y, y0=y0, core=core, skirt=skirt
                ):
                    a = h[Y + j + y - y0, X + i + x - x0]
                    # Mean differences cancel a linear slope on a symmetric window.
                    return float(a[core].mean() - a[skirt].mean())

                v, i, j = max(
                    (vals(i, j), i, j)
                    for i in range(-8, 9)
                    for j in range(-8, 9)
                    if i * i + j * j <= 64
                )
                pos.append(np.array([X + i, Y + j]))
                results.append(
                    [name, kind, radius, X, Y, i, j, round(vals(0, 0), 3), round(v, 3)]
                )
            positions[key] = pos
    save(
        out / "mounds.csv",
        [
            "name",
            "grid",
            "radius",
            "X",
            "Y",
            "east_shift",
            "north_shift",
            "contrast_m",
            "max_contrast_m",
        ],
        results,
    )
    gaps = []
    for k, (p, q) in positions.items():
        for e in ["97", "25"]:
            u, pk = np.array(
                [
                    [int(r["station"]), int(r["peak_offset"])]
                    for r in rows(base / "data/straits/crossings.csv")
                    if r["layer"] == e
                ]
            ).T
            gaps.append(
                [
                    k,
                    e,
                    *[
                        round(float(np.median(abs(pk - b.offset(p, d, u)))), 2)
                        for d in (q, b.summit)
                    ],
                ]
            )
    save(out / "retest.csv", ["anchor", "layer", "tower_gap", "hill_gap"], gaps)


def run(cache, out):
    ground(cache / "ground", out)
    hill(cache / "ground", out)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
