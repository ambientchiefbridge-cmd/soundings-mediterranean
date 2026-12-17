"""Follow the original geographic clue farther north, along Colostrai."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
import rasterio as rio
from rasterio.transform import from_origin
from rasterio.warp import reproject

from strip import base, get, rows, save


def plan(tile, out):
    x0, y0 = 548400, 4359600
    a = np.zeros((400, 600), np.uint8)
    with rio.open(tile) as f:
        reproject(
            rio.band(f, 1),
            a,
            dst_crs="EPSG:7791",
            dst_transform=from_origin(x0, y0, 10, 10),
        )
    _, cc = cv.connectedComponents((a == 80).astype("uint8"))
    assert a[0, -1] == 80
    d = cv.distanceTransform((cc == cc[0, -1]).astype("uint8"), cv.DIST_L2, 5)
    jobs = []
    prior = rows(base / "data/straits/frames.csv") + rows(
        base / "data/tides/frames.csv"
    )
    for j in range(9):
        for i in range(14):
            x, y = x0 + 400 * i + 200, y0 - 400 * j - 200
            count = int(
                ((d > 0) & (d <= 22))[40 * j : 40 * j + 40, 40 * i : 40 * i + 40].sum()
            )
            if count < 120:
                continue
            old = ",".join(
                r["id"]
                for r in prior
                if abs(int(r["X"]) - x) < 600 and abs(int(r["Y"]) - y) < 600
            )
            jobs.append([f"L{len(jobs) + 1:02d}", x, y, count, old])
    save(out / "north.csv", ["id", "X", "Y", "near_cells", "overlap"], jobs)
    print(jobs, flush=True)
    return jobs


if __name__ == "__main__":
    cache, out, tile = map(Path, sys.argv[1:4])
    jobs = plan(tile, out)
    get(
        cache / "img",
        out / "lagoon.csv",
        [
            (k, e, x, y, 480, 1920, cache / "img")
            for e in ["06", "19", "coast", "16", "25"]
            for k, x, y, _, _ in jobs
        ],
    )
