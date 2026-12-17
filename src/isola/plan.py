"""Select fresh windows around Istria and the Kvarner islands."""

import cv2 as cv
import numpy as np
import rasterio as rio
from rasterio.merge import merge
from rasterio.transform import from_origin
from rasterio.warp import reproject
from shapely import STRtree
from shapely.geometry import box

from ..shoals.plan import prior, root
from ..survey_tables import rows, save

source = root / "data/isola"
regions = [
    ("west", 250800, 5046000, 32, 44),
    ("south", 259200, 4993200, 48, 36),
    ("north", 316800, 5024400, 48, 36),
    ("isles", 316800, 4981200, 48, 48),
]


def mosaic(directory):
    dst = directory / "coast.tif"
    merge(
        [directory / "wc12.tif", directory / "n45.tif"],
        bounds=(13.1, 44.18, 14.99, 45.64),
        dst_path=dst,
        dst_kwds={"compress": "deflate", "tiled": True},
    )
    return dst


def select(tile, out):
    old = prior()
    previous = [
        box(int(r["X"]) - 720, int(r["Y"]) - 720, int(r["X"]) + 720, int(r["Y"]) + 720)
        for r in rows(root / "data/shoals/grid.csv")
    ]
    tree = STRtree(list(old.geometries) + previous)
    chosen = []
    totals = []
    for name, x, y, n, m in regions:
        a = np.zeros((120 * m, 120 * n), np.uint8)
        with rio.open(tile) as f:
            reproject(
                rio.band(f, 1),
                a,
                dst_transform=from_origin(x, y, 10, 10),
                dst_crs="EPSG:3765",
            )
        _, lab, stats, _ = cv.connectedComponentsWithStats((a == 80).astype("uint8"))
        sea = (lab == 1 + np.argmax(stats[1:, 4])).astype("uint8")
        shore = cv.distanceTransform(sea, cv.DIST_L2, 5)
        pool = []
        for j in range(1, m - 1):
            for i in range(1, n - 1):
                X, Y = x + 1200 * i + 600, y - 1200 * j - 600
                d = shore[j * 120 : (j + 1) * 120, i * 120 : (i + 1) * 120]
                margin = int(np.sum((d >= 3) & (d <= 14)))
                edges = int(np.sum(d == 1))
                built = int(
                    np.sum(a[j * 120 : (j + 1) * 120, i * 120 : (i + 1) * 120] == 50)
                )
                if margin < 650 or edges < 70 or built > 850 or (d > 0).sum() < 3200:
                    continue
                b = box(X - 720, Y - 720, X + 720, Y + 720)
                gap = round(b.distance(tree.geometries[tree.nearest(b)]))
                if gap >= 100:
                    pool.append(
                        (
                            X,
                            Y,
                            gap,
                            margin,
                            edges,
                            built,
                            margin + 2 * edges - 2 * built,
                        )
                    )
        k = 0
        for v in sorted(pool, key=lambda q: -q[-1]):
            if any(np.hypot(q[2] - v[0], q[3] - v[1]) < 2250 for q in chosen):
                continue
            chosen.append([f"I{len(chosen) + 1:02d}", name, *v])
            k += 1
            if k == 15:
                break
        totals.append([name, (n - 2) * (m - 2), len(pool), k])
        print(totals[-1], flush=True)
    save(
        out / "grid.csv",
        ["id", "region", "X", "Y", "gap_m", "near", "edge", "built", "score"],
        chosen,
    )
    save(out / "regions.csv", ["region", "tried", "eligible", "selected"], totals)
