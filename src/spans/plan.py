"""Select channels between offshore islets and larger land masses from land cover alone."""

import math
from pathlib import Path

import cv2 as cv
import numpy as np
import rasterio as rio
from pyproj import Transformer
from rasterio.transform import from_origin
from rasterio.warp import reproject
from shapely import STRtree
from shapely.geometry import box

from ..shoals.plan import prior
from ..survey_tables import rows, save

root = Path(__file__).resolve().parents[2]
data = root / "data/spans"
ll = Transformer.from_crs(3765, 4326, always_xy=True)
cv.setNumThreads(1)


def old():
    polygons = list(prior().geometries)
    for study in ["shoals", "isola", "drift"]:
        for q in rows(root / "data" / study / "grid.csv"):
            x, y = int(q["X"]), int(q["Y"])
            polygons.append(box(x - 720, y - 720, x + 720, y + 720))
    return STRtree(polygons)


# Buffered blocks cover the eastern coast from Istria to southern Dalmatia.
def blocks():
    for y, a, b in [
        (5060, 230, 350),
        (5020, 230, 390),
        (4980, 270, 430),
        (4940, 310, 470),
        (4900, 350, 470),
        (4860, 390, 510),
        (4820, 390, 590),
        (4780, 430, 630),
        (4740, 510, 670),
    ]:
        for x in range(a, b, 40):
            yield x * 1000, y * 1000


def tile(paths, x, y):
    a = np.zeros((4400, 4400), np.uint8)
    corners = [
        ll.transform(u, v) for u in [x - 2000, x + 42000] for v in [y + 2000, y - 42000]
    ]
    for path in paths:
        with rio.open(path) as src:
            bounds = src.bounds
            if (
                min(t[0] for t in corners) > bounds.right
                or max(t[0] for t in corners) < bounds.left
                or min(t[1] for t in corners) > bounds.top
                or max(t[1] for t in corners) < bounds.bottom
            ):
                continue
            reproject(
                rio.band(src, 1),
                a,
                dst_crs=3765,
                dst_transform=from_origin(x - 2000, y + 2000, 10, 10),
                init_dest_nodata=False,
            )
    return a


def find(a, x, y):
    _, ocean, stats, _ = cv.connectedComponentsWithStats(np.uint8(a == 80))
    water = ocean == 1 + stats[1:, 4].argmax()
    if water.sum() < 150000:
        return
    n, land, st, centre = cv.connectedComponentsWithStats(np.uint8(~water))
    for i in range(1, n):
        left, top, w, h, size = map(int, st[i])
        if (
            size < 6
            or size > 2400
            or max(w, h) > 130
            or not all(200 <= c < 4200 for c in centre[i])
        ):
            continue
        u, v = left - 58, top - 58
        labels = land[v : top + h + 58, u : left + w + 58]
        bigger = (labels > 0) & (st[labels, 4] >= max(24, size * 2))
        if not bigger.any():
            continue
        d, idx = cv.distanceTransformWithLabels(
            np.uint8(~bigger), cv.DIST_L2, 5, labelType=cv.DIST_LABEL_PIXEL
        )
        ry, rx = np.where(labels == i)
        k = np.argmin(d[ry, rx])
        sy, sx = int(ry[k]), int(rx[k])
        if not 7 <= d[sy, sx] <= 45:
            continue
        ty, tx = map(int, np.argwhere(bigger & (idx == idx[sy, sx]))[0])
        if np.count_nonzero(
            labels[
                np.rint(np.linspace(sy, ty, 31)).astype(int)[3:-3],
                np.rint(np.linspace(sx, tx, 31)).astype(int)[3:-3],
            ]
        ):
            continue
        X = x - 1995 + 10 * (u + sx)
        Y = y + 1995 - 10 * (v + sy)
        dx, dy = (tx - sx) * 10, (sy - ty) * 10
        gap = math.hypot(dx, dy)
        built = int((a[v : top + h + 58, u : left + w + 58] == 50).sum())
        yield X, Y, dx, dy, round(gap, 2), size, int(st[labels[ty, tx], 4]), built


def run(paths, out):
    tree = old()
    found = []
    for x, y in blocks():
        a = tile(paths, x, y)
        for X, Y, dx, dy, gap, size, other, built in find(a, x, y):
            cx, cy = X + dx // 2, Y + dy // 2
            extent = box(cx - 410, cy - 410, cx + 410, cy + 410)
            sep = round(extent.distance(tree.geometries[tree.nearest(extent)]))
            lng, lat = ll.transform(cx, cy)
            if not 42.35 < lat < 45.52 or lng < 13.45 or lng > 18.55:
                continue
            found.append(
                [
                    X,
                    Y,
                    dx,
                    dy,
                    gap,
                    size,
                    other,
                    built,
                    sep,
                    round(lng, 6),
                    round(lat, 6),
                ]
            )
    columns = [
        "X",
        "Y",
        "dx",
        "dy",
        "length",
        "area",
        "other",
        "built",
        "clearance",
        "longitude",
        "latitude",
    ]
    save(out / "channels.csv", columns, found)
    print(len(found), sum(q[8] >= 100 for q in found), flush=True)


def choose(out):
    selected = []
    for v in rows(out / "channels.csv"):
        if int(v["clearance"]) < 100:
            continue
        x, y, u, w = [int(v[k]) for k in ["X", "Y", "dx", "dy"]]
        selected.append([f"J{len(selected) + 1:03}", x, y, u, w])
    selected.extend(
        [
            ["Pasman", 408215, 4871425, -260, -170],
            ["Babuljas", 419625, 4863275, 120, 225],
            ["Ricul", 410945, 4871395, 305, 195],
            ["Galesnjak", 410805, 4871355, -180, 140],
        ]
    )
    for row in selected:
        _, x, y, dx, dy = row
        d = math.hypot(dx, dy)
        row.extend([round(x + dx / 2 + 245 * dy / d), round(y + dy / 2 - 245 * dx / d)])
    save(out / "routes.csv", ["id", "X", "Y", "dx", "dy", "cx", "cy"], selected)
