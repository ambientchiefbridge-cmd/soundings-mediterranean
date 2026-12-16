import json
from pathlib import Path

import cv2
import numpy as np

root = Path(__file__).resolve().parents[2]
s = root / "scratch" / "seabed"
jobs = [
    ("map" + str(i), "elevacions_franja_litoral", x * 1000, y * 1000, 48000, 1500)
    for i, (x, y) in enumerate(
        [
            (300, 4500),
            (312, 4530),
            (348, 4551),
            (383, 4557),
            (450, 4597),
            (494, 4620),
            (502, 4655),
            (506, 4690),
        ]
    )
]
import csv
from functools import lru_cache

import shapely
import shapely.geometry as sg
from pyproj import Transformer

tr = lru_cache(None)(lambda z: Transformer.from_crs(32600 + z, 25831, always_xy=True))
hist = json.loads((root / "data/windows.json").read_bytes()) + [
    json.loads((root / "data/iunca.json").read_bytes())
]
last = [
    sg.Polygon(
        [
            tr(r["zone"]).transform(x, y)
            for x, y in sg.box(
                r["X"], r["Y"] - 10240, r["X"] + 10240, r["Y"]
            ).exterior.coords
        ]
    )
    for r in hist
]
for row in csv.DictReader(
    (root / "data/archive.csv").read_text(encoding="utf8").splitlines()
):
    t = Transformer.from_crs(row["crs"], 25831, always_xy=True)
    last.append(
        sg.Polygon(
            [
                t.transform(*xy)
                for xy in sg.box(*map(float, row["bounds"].split(","))).exterior.coords
            ]
        )
    )
tree = shapely.STRtree(last)
grids = {}
for i, (_, _, X, Y, w, n) in enumerate(jobs):
    a = cv2.imread(str(s / f"map{i}.png"), -1)
    j, k = np.where((a[:, :, 3] > 0) & (a[:, :, 2] >= 181) & (a[:, :, 2] <= 232))
    x = ((X - w // 2 + k * 32 + 16) // 3000) * 3000 + 1500
    y = ((Y + w // 2 - j * 32 - 16) // 3000) * 3000 + 1500
    seg = np.unique(x * 10000000 + y, return_counts=True)
    for m, n in zip(*seg):
        X0, Y0 = map(int, divmod(m, 10000000))
        new = sg.box(X0 - 1500, Y0 - 1500, X0 + 1500, Y0 + 1500)
        dx = min(new.distance(last[j]) for j in tree.query_nearest(new))
        if dx < 500 or n < 320:
            continue
        key = (X0, Y0)
        if key not in grids or grids[key][0] < n:
            grids[key] = (int(n), i, round(dx))
if __name__ == "__main__":
    grouped = []
    for i in range(8):
        group = sorted(
            [(n, x, y, d) for (x, y), (n, j, d) in grids.items() if i == j],
            reverse=True,
        )
        print(i, len(group), group[:2])
        for j, (n, x, y, d) in enumerate(group):
            grouped.append(
                dict(
                    id=f"G{i}{j + 1:02}",
                    region=i,
                    rank=j + 1,
                    X=x,
                    Y=y,
                    count=n,
                    gap_m=d,
                )
            )
    arr = sorted(grouped, key=lambda a: (a["rank"], a["region"]))
    (s / "design.json").write_text(json.dumps(arr, indent=2))
    print(len(arr))
    expected = list(
        csv.DictReader((root / "data/seabed/grid.csv").read_text().splitlines())
    )
    assert {r["id"]: tuple(str(r[k]) for k in ("X", "Y", "gap_m")) for r in arr} == {
        r["id"]: tuple(r[k] for k in ("X", "Y", "gap_m")) for r in expected
    }
