"""Select new lagoon-edge frames from WorldCover independently of the town plans."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
import rasterio as rio
from lag import base
from rasterio.transform import from_origin
from rasterio.warp import reproject

sys.path.insert(0, str(base / "src/cape"))
from strip import get, rows, save, years


def plan(tile, out):
    x0, y0 = 455200, 4398400
    a = np.zeros((480, 480), np.uint8)
    with rio.open(tile) as f:
        reproject(
            rio.band(f, 1),
            a,
            dst_crs="EPSG:7791",
            dst_transform=from_origin(x0, y0, 10, 10),
        )
    _, cc = cv.connectedComponents((a == 80).astype("uint8"))
    assert a[298, 278] == 80
    water = cc == cc[298, 278]
    ds = cv.distanceTransform(water.astype("uint8"), cv.DIST_L2, 5)
    old = rows(base / "data/tides/frames.csv") + rows(base / "data/straits/frames.csv")
    jobs = []
    for j in range(12):
        for i in range(12):
            x, y = x0 + i * 400 + 200, y0 - j * 400 - 200
            if x > 459400 or y > 4397800:
                continue
            if x > 458200 and y > 4396200:
                continue
            block = ds[40 * j : 40 * j + 40, 40 * i : 40 * i + 40]
            wet = int(((block > 0) & (block < 23)).sum())
            if wet < 130:
                continue
            if any(
                abs(int(r["X"]) - x) < 600 and abs(int(r["Y"]) - y) < 600 for r in old
            ):
                continue
            jobs.append([f"W{len(jobs) + 1:02d}", x, y, wet])
    save(out / "frames.csv", ["id", "X", "Y", "edge_cells"], jobs)
    print(len(jobs), flush=True)
    return jobs


def download(cache, out, tile):
    plans = plan(tile, out)
    years.update({"map": "CTR_1994_2000_GB"})
    get(
        cache,
        out / "wide.csv",
        [
            (k, e, 457200, 4396000, 4800, 2100, cache)
            for k, e in [
                ("wide", "map"),
                ("wide", "54"),
                ("wide", "06"),
                ("wide", "25"),
            ]
        ],
    )
    get(
        cache,
        out / "images.csv",
        [
            (k, e, x, y, 480, 1600, cache)
            for e in ["06", "25", "54", "19", "16"]
            for k, x, y, _ in plans
        ],
    )


if __name__ == "__main__":
    download(*map(Path, sys.argv[1:4]))
