"""Look for short cross-headland barriers and shallow ridges beside them."""

import io
import math
import re
import zipfile

import cv2 as cv
import numpy as np
from pyproj import Transformer
from shapely import STRtree
from shapely.geometry import LineString, box

from ..survey_tables import rows, save

cv.setNumThreads(1)
years = ["2023", "2002", "1956", "2014"]


def contours(path):
    with zipfile.ZipFile(path) as z:
        kmz = z.read(z.namelist()[0])
    with zipfile.ZipFile(io.BytesIO(kmz)) as k:
        text = k.read("doc.kml").decode()
    tr = Transformer.from_crs(4326, 25831, always_xy=True)
    curves = []
    labels = []
    for label, coords in re.findall(
        r"ELEVATION:</td><td>(-?\d+)\s*</td>.*?<coordinates>(.*?)</coordinates>",
        text,
        re.DOTALL,
    ):
        if -int(label) not in [1, 2, 4, 5]:
            continue
        ll = np.fromstring(coords.strip().replace(",", " "), sep=" ").reshape(-1, 3)
        if len(ll) < 2:
            continue
        curves.append(LineString(np.column_stack(tr.transform(ll[:, 0], ll[:, 1]))))
        labels.append(-int(label))
    return STRtree(curves), labels


def marine(tree, labels, x, y, depths):
    area = box(x - 164, y - 164, x + 164, y + 164)
    points = []
    for j in sorted(tree.query(area)):
        if labels[j] not in depths:
            continue
        sub = tree.geometries[j].intersection(area)
        for piece in getattr(sub, "geoms", [sub]):
            if piece.length < 1:
                continue
            for d in np.arange(1, piece.length, 6):
                a, b = piece.interpolate(d).coords[0]
                if all((a - p[0]) ** 2 + (b - p[1]) ** 2 >= 25 for p in points):
                    points.append((a, b, labels[j]))
    return points


def candidates(r, tree, labels, role):
    x, y = int(r["X"]), int(r["Y"])
    angle = float(r["angle"])
    if role in ["shallow", "deeper"]:
        pts = marine(tree, labels, x, y, [1, 2] if role == "shallow" else [4, 5])
        return [(a - x, b - y, t, d) for a, b, d in pts for t in range(0, 180, 10)]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    mid = {"neck": 0, "back": -55, "cap": 55}[role]
    return [
        (c * u - s * v, s * u + c * v, angle + 90 + t, 0)
        for u in range(mid - 15, mid + 16)
        for v in range(-6, 7, 3)
        for t in range(-40, 41, 10)
    ]


def photos(folder, k):
    a = []
    for y in years:
        im = cv.imread(str(folder / f"{k}-{y}.jpg"))
        if im is None:
            raise ValueError(k, y)
        im = cv.resize(im, (800, 800), interpolation=cv.INTER_AREA)
        if y == "2023":
            b, g, r = cv.split(im.astype("float32"))
            water = (g > r + 4) & (b > r + 8) & (r < 154)
        if y == "2014":
            land = im[:, :, 1] < 249
        z = im[:, :, 1].astype("float32")
        a.append(cv.GaussianBlur(z, (7, 7), 1.15))
    return np.array(a), land, water


def grid(h):
    east, north, t, _ = np.asarray(h).T
    c, s = np.cos(np.radians(t)), np.sin(np.radians(t))
    j = np.arange(-8, 9)[None, :, None]
    v = np.array([-3, 0, 3])
    a = east[:, None, None] + c[:, None, None] * j - s[:, None, None] * v
    b = north[:, None, None] + s[:, None, None] * j + c[:, None, None] * v
    return np.rint(399.5 + 2 * a).astype(int), np.rint(399.5 - 2 * b).astype(int)


def response(z):
    # Signed amplitude of the weaker of the two centre-to-flank differences.
    u = z[..., 1] - z[..., 0]
    v = z[..., 1] - z[..., 2]
    return np.maximum(np.minimum(u, v), 0) - np.maximum(np.minimum(-u, -v), 0)


def measure(img, h, sea):
    if not h:
        return [0, 0, 0, 0, 0] + [""] * 12
    a, land, water = img
    x, y = grid(h)
    use = (~land[y, x] & water[y, x]) if sea else land[y, x]
    ok = use.all(axis=-1)
    eligible = ok.sum(axis=-1) >= 13
    blank = [len(h), int(eligible.sum()), 0, 0, 0] + [""] * 12
    if not eligible.any():
        return blank
    z = response(a[:, y, x])
    # Keep a fixed sign per date, allowing it to switch across the three photos.
    valid = ok[None, :, :]
    levels = np.array([4, 4, 4, 3])[:, None, None]
    hi = (z > levels) & valid
    lo = (z < -levels) & valid
    g = np.where((hi.sum(axis=-1) >= lo.sum(axis=-1))[..., None], hi, lo)
    joint = g[:3].all(axis=0).sum(axis=1)
    pair = g[:2].all(axis=0).sum(axis=1)
    first = g[0].sum(axis=1)
    rank = np.where(eligible, 10000 * joint + 100 * pair + first, -1)
    j = int(rank.argmax())
    return [
        len(h),
        int(eligible.sum()),
        int(((first >= 12) & eligible).sum()),
        int(((pair >= 12) & eligible).sum()),
        int(((joint >= 12) & eligible).sum()),
        *[round(float(t), 3) for t in h[j]],
        int(ok[j].sum()),
        *[int(m) for m in g[:, j, :].sum(1)],
        int(pair[j]),
        int(joint[j]),
        int((g[:3, j, :].all(axis=0) & g[3, j, :]).sum()) if not sea else "",
    ]


def run(folder, depth, out):
    tree, labels = contours(depth)
    result = []
    for r in rows(out / "heads.csv"):
        img = photos(folder, r["id"])
        for role in ["neck", "cap", "back", "shallow", "deeper"]:
            h = candidates(r, tree, labels, role)
            result.append(
                [
                    r["id"],
                    r["fresh"],
                    role,
                    *measure(img, h, role in ("shallow", "deeper")),
                ]
            )
    save(
        out / "scores.csv",
        [
            "id",
            "fresh",
            "role",
            "trials",
            "eligible",
            "first_pass",
            "two_pass",
            "three_pass",
            "east",
            "north",
            "angle",
            "depth",
            "usable",
            *years,
            "pair",
            "joint",
            "all_four",
        ],
        result,
    )
