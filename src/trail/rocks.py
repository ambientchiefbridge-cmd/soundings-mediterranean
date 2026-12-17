"""Condition line-of-sight tests on facing one of several visible rock groups."""

import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon, shape
from shapely.ops import linemerge, nearest_points, unary_union
from sky import fit, profile, surfaces

from strip import base, rows, save


def outcrops(tiles):
    v = json.loads(next(tiles.glob("ferrato-dbgt*.json")).read_bytes())["features"]
    line = linemerge(unary_union([shape(z["geometry"]) for z in v]))
    polys = [
        Polygon(q)
        for q in line.geoms
        if q.is_ring and q.distance(Point(553300, 4351350)) < 1100
    ]
    polys.sort(key=lambda p: p.centroid.x)
    assert len(polys) == 8
    # A small, persistent outcrop west of the main one does not have its own coastal line.
    polys.append(Point(553624, 4351036).buffer(2.5))
    names = [
        "Ilixi beach",
        "Ilixi east",
        "Figu middle",
        "Figu SE",
        "Figu east",
        "Figu NE",
        "Figu outer",
        "Cape east",
        "Figu west",
    ]
    return dict(zip(names, polys, strict=True))


def run(tiles, dem, out):
    rasters = surfaces(tiles, dem)
    a = rasters[0]
    shapes = outcrops(tiles)
    controls = []
    joint = []
    marks = []
    for k, X, Y in [("C34", 553800, 4351000), ("C35", 554200, 4351000)]:
        for q in rows(base / "data/cape/members.csv"):
            if q["id"] == k:
                marks.append(
                    (
                        k,
                        Point(
                            X + (int(q["column"]) - 479.5) * 0.5,
                            Y - (int(q["row"]) - 479.5) * 0.5,
                        ),
                    )
                )
    for k, p in shapes.items():
        # Take 16 evenly spaced positions along each 5 and 13 m buffer.
        for rad in [5, 13]:
            track = p.buffer(rad).exterior
            for i in range(16):
                pt = track.interpolate(i / 16, normalized=True)
                x, y = pt.x, pt.y
                if (
                    any(g.covers(pt) for g in shapes.values())
                    or a[round(y) - 4350000, round(x) - 550000] >= 1.2
                ):
                    continue
                stone = nearest_points(p, pt)[0]
                bearing = np.degrees(np.arctan2(stone.x - x, stone.y - y)) % 360
                v, _near, _far = profile(x, y, rasters)
                d = [
                    round(min(pt.distance(t) for j, t in marks if j == m), 1)
                    for m in ["C34", "C35"]
                ]
                ex, ey = np.asarray(p.exterior.coords).T[:2]
                relative = (
                    np.degrees(np.arctan2(ex - x, ey - y)) - bearing + 180
                ) % 360 - 180
                edges = bearing + np.array([np.min(relative), np.max(relative)])
                for lens in ["rectilinear", "equidistant"]:
                    for wide in [False, True]:
                        (err, fov, az, h0, sl, _e), strict = fit(
                            v, lens, wide, bearing, edges
                        )
                        fields = [""] * 7
                        if strict:
                            fields = [
                                round(float(value), n)
                                for value, n in zip(
                                    strict, [3, 0, 1, 2, 4, 1, 1], strict=True
                                )
                            ]
                        joint.append(
                            [k, rad, i, *d, lens, "wide" if wide else "base", *fields]
                        )
                        controls.append(
                            [
                                k,
                                rad,
                                i,
                                round(x, 1),
                                round(y, 1),
                                *d,
                                lens,
                                "wide" if wide else "base",
                                round(err, 3),
                                fov,
                                az,
                                round(h0, 2),
                                round(sl, 4),
                            ]
                        )
        print(k, len(controls), flush=True)
    save(
        out / "joint.csv",
        [
            "group",
            "buffer_m",
            "index",
            "nearest_C34_m",
            "nearest_C35_m",
            "lens",
            "horizon",
            "rmse_px",
            "width_deg",
            "azimuth_deg",
            "centre_row",
            "slope",
            "left_col",
            "right_col",
        ],
        joint,
    )
    save(
        out / "viewpoints.csv",
        [
            "group",
            "buffer_m",
            "index",
            "X",
            "Y",
            "nearest_C34_m",
            "nearest_C35_m",
            "lens",
            "horizon",
            "rmse_px",
            "width_deg",
            "azimuth_deg",
            "centre_row",
            "slope",
        ],
        controls,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
