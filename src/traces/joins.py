"""Compare fitted ends, the angle at a projected intersection, and the local habitat."""

import sys, numpy as np
from pathlib import Path
from audit import records
from giens import scan, urls, get, shape
from shapely.geometry import LineString, Point


def xy(r):
    t = np.deg2rad(float(r["angle"]))
    p = np.array([float(r["X"]), float(r["Y"])])
    v = np.array([np.cos(t), np.sin(t)])
    return p, v * float(r["length"]) / 2


def endpoints(r):
    p, u = xy(r)
    return np.array([p - u, p + u])


def inspect(dest, folder):
    result = []
    for path, csvname, links in [
        (dest, "crests", "links"),
        (dest / "new", "ridges", "pairs"),
    ]:
        by = {r["id"]: r for r in records(path / (csvname + ".csv"))}
        for b in records(path / (links + ".csv")):
            if b["type"] != "corner":
                continue
            a, c = [by[b[k]] for k in ["first", "second"]]
            p, u = xy(a)
            q, v = xy(c)
            m, n = np.linalg.solve(np.column_stack((u, -v)), q - p)
            inter = p + m * u
            gap = LineString(endpoints(a)).distance(LineString(endpoints(c)))
            result.append(
                [
                    a["id"],
                    c["id"],
                    b["difference_deg"],
                    round(gap, 2),
                    *inter.round(2),
                    round((abs(m) - 1) * np.linalg.norm(u), 2),
                    round((abs(n) - 1) * np.linalg.norm(v), 2),
                ]
            )
    scan.write(
        dest / "junctions.csv",
        "first second angle min_separation_m projected_X projected_Y extension_first_m extension_second_m",
        result,
    )
    item = next(
        t for t in urls() if t[0] == "West" and t[1].endswith("biocenose_aamp_pol")
    )
    polys = [(shape(f["geometry"]), f["properties"]) for f in get(item, folder)]
    a = []
    for r in records(dest / "crests.csv"):
        line = LineString(endpoints(r))
        frac = [0.0] * 4
        for g, p in polys:
            if g.intersects(line):
                i = {"1120-1": 0, "1110-5": 2, "1110-6": 2, "1110-7": 2}.get(
                    p["cod_ch2004"], 1 if "dead" in p["lib_eunis"] else 3
                )
                frac[i] += line.intersection(g).length / line.length
        a.append(
            [
                r["id"],
                round(line.distance(Point(955134, 6223016)), 2),
                *np.round(frac, 4),
            ]
        )
    scan.write(
        dest / "habitats.csv", "axis distance_H12_m Posidonia dead_matte sand other", a
    )


if __name__ == "__main__":
    inspect(*map(Path, sys.argv[1:]))
