"""New nearshore windows, central Dalmatia. All grid positions use HTRS96/TM."""

import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2 as cv
import numpy as np
import rasterio as rio
import requests
import shapely
from pyproj import Transformer
from rasterio.transform import from_origin
from rasterio.warp import reproject
from shapely.geometry import Polygon, box

from ..survey_tables import rows, save

root = Path(__file__).resolve().parents[2]


def prior():
    data = root / "data"
    old = json.loads((data / "windows.json").read_bytes()) + [
        json.loads((data / "iunca.json").read_bytes())
    ]
    bounds = [
        (32600 + q["zone"], [q["X"], q["Y"] - 10240, q["X"] + 10240, q["Y"]])
        for q in old
    ]
    bounds += [
        (q["crs"], [float(t) for t in q["bounds"].split(",")])
        for q in rows(data / "archive.csv")
    ]
    transforms = {k: Transformer.from_crs(k, 3765, always_xy=True) for k, _ in bounds}
    polys = [
        Polygon([transforms[k].transform(x, y) for x, y in box(*b).exterior.coords])
        for k, b in bounds
    ]
    for l in ["crossings", "prehistory"]:
        polys.extend(
            box(x - 1600, y - 1600, x + 1600, y + 1600)
            for r in rows(data / l / "windows.csv")
            for x, y in [(int(r["X"]), int(r["Y"]))]
        )
    return shapely.STRtree(polys)


def select(tile, out):
    tree = prior()
    # Non-overlapping 1,200 m cores. The image has a 120 m strip for context on each side.
    w = np.zeros((4800, 7200), np.uint8)
    with rio.open(tile) as f:
        reproject(
            rio.band(f, 1),
            w,
            dst_transform=from_origin(432000, 4848000, 10, 10),
            dst_crs="EPSG:3765",
        )
    _, lab, stats, _ = cv.connectedComponentsWithStats((w == 80).astype("uint8"))
    marine = np.argmax(stats[1:, 4]) + 1
    sea = (lab == marine).astype("uint8")
    dist = cv.distanceTransform(sea, cv.DIST_L2, 5)
    edge = (dist > 0) & (dist < 1.1)
    choices = []
    for j in range(1, 39):
        for i in range(1, 59):
            X, Y = 432600 + i * 1200, 4847400 - j * 1200
            scope = (
                "Sibenik"
                if Y > 4831200
                else "Solta"
                if Y < 4810800
                else "Rogoznica"
                if X < 462000
                else "Trogir"
                if X < 482400
                else "Kastela"
            )
            sub = np.s_[j * 120 : (j + 1) * 120, i * 120 : (i + 1) * 120]
            shore = int(edge[sub].sum())
            near = int(((dist[sub] >= 3) & (dist[sub] <= 14)).sum())
            built = int((w[sub] == 50).sum())
            wet = int(sea[sub].sum())
            if near < 800 or shore < 90 or wet < 3800 or built > 950:
                continue
            g = box(X - 720, Y - 720, X + 720, Y + 720)
            gap = round(g.distance(tree.geometries[tree.nearest(g)]))
            if gap < 100:
                continue
            choices.append(
                (
                    scope,
                    X,
                    Y,
                    gap,
                    shore,
                    near,
                    built,
                    wet,
                    round(near + shore * 2 - built * 1.4),
                )
            )
    plan = []
    for k in ["Sibenik", "Rogoznica", "Trogir", "Kastela", "Solta"]:
        t = [r for r in choices if r[0] == k]
        picked = []
        for q in sorted(t, key=lambda r: -r[-1]):
            if any(np.hypot(q[1] - a[1], q[2] - a[2]) < 2250 for a in picked):
                continue
            picked.append(q)
            plan.append([f"D{len(plan) + 1:02d}", *q])
            if len(picked) == 12:
                break
        print(k, len(t), len(picked), flush=True)
    save(
        out / "grid.csv",
        ["id", "sector", "X", "Y", "gap_m", "shore", "near", "built", "sea", "score"],
        plan,
    )


def job(cache, r):
    k, year, X, Y, w, n = r
    path = "dof" if year in ["2011", "lidar"] else "inspire/orthophoto_" + year
    layer = {
        "2011": "DOF5_2011",
        "lidar": "DOF_LIDAR_2022_2023",
        "2014-2016": "OI.OrthoImagery",
        "2017": "OI.OrthoImagery",
        "2018": "OI.OrthoImagery",
    }.get(year, "OI.OrthoimageCoverage")
    p = cache / (k + "-" + year + ".jpg")
    q = requests.Request(
        "GET",
        "https://geoportal.dgu.hr/services/" + path + "/wms",
        params={
            "service": "WMS",
            "version": "1.3.0",
            "request": "GetMap",
            "layers": layer,
            "styles": "",
            "crs": "EPSG:3765",
            "bbox": ",".join(
                map(str, [X - w // 2, Y - w // 2, X + w // 2, Y + w // 2])
            ),
            "width": n,
            "height": n,
            "format": "image/jpeg",
        },
    ).prepare()
    if not p.exists():
        for _ in range(2):
            try:
                resp = requests.get(
                    q.url,
                    headers={
                        "User-Agent": "Soundings/1.0 (+https://github.com/ambientchiefbridge-cmd/soundings-mediterranean)"
                    },
                    timeout=40,
                )
                if resp.ok and resp.content.startswith(b"\xff\xd8"):
                    p.write_bytes(resp.content)
                    break
            except requests.RequestException:
                pass
    if not p.exists():
        print("Missing", k, year, flush=True)
        return [*r, "", "", q.url]
    img = cv.imread(str(p))
    assert img.shape == (n, n, 3)
    coverage = round(float(np.mean(img.min(axis=2) < 248)), 5)
    print(k, year, coverage, flush=True)
    return [*r, coverage, hashlib.sha256(p.read_bytes()).hexdigest(), q.url]


def acquire(cache, p, jobs):
    cache.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(3) as ex:
        vals = list(ex.map(lambda r: job(cache, r), jobs))
    save(
        p,
        ["id", "series", "X", "Y", "width", "pixels", "nonwhite", "sha256", "url"],
        vals,
    )


if __name__ == "__main__":
    tile, cache, out = map(Path, sys.argv[1:4])
    select(tile, out)
    if "--download" in sys.argv:
        acquire(
            cache,
            out / "images.csv",
            [
                (q["id"], year, int(q["X"]), int(q["Y"]), 1440, 2400)
                for year in ["2023", "2021"]
                for q in rows(out / "grid.csv")
            ],
        )
