"""Select a continuous strip northeast of Capo Ferrato. Distances in EPSG:7791."""

import csv
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
import rasterio as rio
from rasterio.transform import from_origin
from rasterio.warp import reproject

base = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(base / "src/tides"))
from images import get, years


def save(p, h, v):
    with p.open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f, lineterminator=chr(10))
        w.writerow(h)
        w.writerows(v)


def rows(p):
    with p.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def choose(tile, out):
    x0, y0 = 550400, 4356400
    land = np.zeros((720, 520), np.uint8)
    with rio.open(tile) as f:
        reproject(
            rio.band(f, 1),
            land,
            dst_crs="EPSG:7791",
            dst_transform=from_origin(x0, y0, 10, 10),
        )
    wet = (land == 80).astype("uint8")
    _n, cc, _stats, _c = cv.connectedComponentsWithStats(wet)
    sea = (cc == cc[0, -1]).astype("uint8")
    ds = cv.distanceTransform(sea, cv.DIST_L2, 5)
    prior = rows(base / "data/straits/frames.csv") + rows(
        base / "data/tides/frames.csv"
    )
    frames = []
    for j in range(1, 16):
        for i in range(2, 12):
            x, y = x0 + 400 * i + 200, y0 - 400 * j - 200
            if y < 4350400 and x < 553600:
                continue
            s = ds[40 * j : 40 * j + 40, 40 * i : 40 * i + 40]
            count = int(((s > 0) & (s <= 36)).sum())
            if count < 65:
                continue
            old = ",".join(
                r["id"]
                for r in prior
                if abs(int(r["X"]) - x) < 600 and abs(int(r["Y"]) - y) < 600
            )
            frames.append([f"C{len(frames) + 1:02d}", x, y, count, old])
    save(out / "frames.csv", ["id", "X", "Y", "near_cells", "overlap"], frames)
    print("Selected", len(frames), flush=True)
    return frames


def download(cache, out, frames):
    years.update(
        {"map": "CTR_1994_2000_GB", "10": "ortofoto_2010", "13": "ortofoto_2013"}
    )
    jobs = [
        ("north", "map", 552000, 4354200, 4200, 2100, cache),
        ("south", "map", 553200, 4351000, 4200, 2100, cache),
    ]
    jobs.extend(
        (k, e, x, y, 480, 1920, cache)
        for e in ("coast", "19", "06")
        for k, x, y, _, _ in frames[::-1]
    )
    get(cache, out / "images.csv", jobs)


if __name__ == "__main__":
    cache, out, tile = map(Path, sys.argv[1:4])
    download(cache, out, choose(tile, out))
