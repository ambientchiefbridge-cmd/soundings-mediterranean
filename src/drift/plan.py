"""Choose southern Adriatic shoreline by land cover, before opening aerials."""

import cv2 as cv
import numpy as np
import rasterio as rio
from rasterio.transform import from_origin
from rasterio.warp import reproject
from shapely import STRtree
from shapely.geometry import box

from ..shoals.plan import prior, root
from ..survey_tables import rows, save

source = root / "data/drift"
boxes = [
    ("northwest", 456000, 4800000, 43, 26),
    ("northeast", 507600, 4800000, 51, 26),
    ("southwest", 478800, 4768800, 51, 38),
    ("southeast", 540000, 4768800, 50, 38),
]


def select(tile, out):
    prev = list(prior().geometries)
    for k in ["shoals", "isola"]:
        for v in rows(root / "data" / k / "grid.csv"):
            x, y = int(v["X"]), int(v["Y"])
            prev.append(box(x - 720, y - 720, x + 720, y + 720))
    tree = STRtree(prev)
    chosen = []
    totals = []
    for name, x, y, n, m in boxes:
        a = np.zeros((120 * m, 120 * n), np.uint8)
        with rio.open(tile) as f:
            reproject(
                rio.band(f, 1), a, dst_transform=from_origin(x, y, 10, 10), dst_crs=3765
            )
        _, lab, stats, _ = cv.connectedComponentsWithStats((a == 80).astype("uint8"))
        sea = (lab == 1 + np.argmax(stats[1:, 4])).astype("uint8")
        dist = cv.distanceTransform(sea, cv.DIST_L2, 5)
        pool = []
        for j in range(1, m - 1):
            for i in range(1, n - 1):
                X, Y = x + 1200 * i + 600, y - 1200 * j - 600
                sub = np.s_[j * 120 : j * 120 + 120, i * 120 : i * 120 + 120]
                d = dist[sub]
                edge = int((d == 1).sum())
                margin = int(((d >= 2) & (d <= 8)).sum())
                built = int((a[sub] == 50).sum())
                if edge < 85 or margin < 550 or (d > 0).sum() < 3150 or built > 500:
                    continue
                b = box(X - 720, Y - 720, X + 720, Y + 720)
                gap = round(b.distance(tree.geometries[tree.nearest(b)]))
                if gap >= 100:
                    pool.append(
                        (X, Y, gap, edge, margin, built, margin + edge - 2 * built)
                    )
        k = 0
        for v in sorted(pool, key=lambda r: -r[-1]):
            if any(np.hypot(q[2] - v[0], q[3] - v[1]) < 2250 for q in chosen):
                continue
            chosen.append([f"F{len(chosen) + 1:02d}", name, *v])
            k += 1
            if k == 14:
                break
        totals.append([name, (n - 2) * (m - 2), len(pool), k])
        print(totals[-1], flush=True)
    save(
        out / "grid.csv",
        ["id", "sector", "X", "Y", "gap_m", "edge", "near", "built", "score"],
        chosen,
    )
    save(out / "regions.csv", ["sector", "tried", "eligible", "selected"], totals)
