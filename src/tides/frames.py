import csv
import json
from pathlib import Path

import cv2 as cv
import numpy as np
import rasterio as rio
from pyproj import Transformer
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject


def run(k, outdir):
    out = []
    to_geo = Transformer.from_crs(7791, 4326, always_xy=True)
    source = [
        (r["X"], r["Y"])
        for r in json.load(
            (Path(__file__).resolve().parents[2] / "data/windows.json").open()
        )
        if r["zone"] == 32
    ]
    for region, lon, lat in [
        ("Asinara", 8.295, 40.982),
        ("Sulcis", 8.398, 39.060),
        ("Cagliari", 9.392, 39.14),
        ("Olbia", 9.602, 40.935),
        ("Sinis", 8.405, 39.90),
        ("Sarrabus", 9.570, 39.17),
        ("NE", 9.493, 41.15),
        ("SW", 8.664, 38.964),
    ]:
        x0, y0 = Transformer.from_crs(4326, 7791, always_xy=True).transform(lon, lat)
        x0 = round(x0 / 800) * 800 - 12800
        y0 = round(y0 / 800) * 800 + 12800
        v = np.zeros((2560, 2560), np.uint8)
        for f in sorted(k.glob("N??E???.tif")):
            with rio.open(f) as src:
                reproject(
                    rio.band(src, 1),
                    v,
                    dst_transform=from_origin(x0, y0, 10, 10),
                    dst_crs="EPSG:7791",
                    init_dest_nodata=False,
                    resampling=Resampling.nearest,
                )
        wet = (v == 80).astype(np.uint8)
        shore = cv.distanceTransform(wet, cv.DIST_L2, 5)
        _n, c, st, _ = cv.connectedComponentsWithStats(1 - wet)
        small = (st[:, 4] > 4) & (st[:, 4] < 600)
        small[0] = False
        scores = []
        for a in range(32):
            for b in range(32):
                y = y0 - 800 * a - 400
                x = x0 + 800 * b + 400
                gap = min(max(abs(x - X), abs(y - Y)) for X, Y in source)
                if gap < 12000:
                    continue
                q = np.s_[a * 80 : a * 80 + 80, b * 80 : b * 80 + 80]
                z = shore[q]
                if not 0.38 < wet[q].mean() < 0.97 or (v[q] == 50).sum() > 100:
                    continue
                score = (
                    ((z > 1.5) & (z < 16)).sum()
                    + 4 * min(180, small[c[q]].sum())
                    - 3 * (v[q] == 50).sum()
                )
                scores.append((int(score), x, y))
        added = 0
        for score, x, y in sorted(scores, reverse=True):
            if any((x - w[2]) ** 2 + (y - w[3]) ** 2 < 1650**2 for w in out):
                continue
            l, h = to_geo.transform(x, y)
            out.append(
                [f"S{1 + len(out):02d}", region, x, y, round(l, 6), round(h, 6), score]
            )
            added += 1
            if added >= 7:
                break
    with (outdir / "frames.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "region", "X", "Y", "lon", "lat", "score"])
        w.writerows(out)
    print(len(out), out[::7])
