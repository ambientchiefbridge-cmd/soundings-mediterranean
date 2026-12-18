"""Check fixed edges on older photos and compare displaced parallels."""

import io
import math
import re
import zipfile

import cv2 as cv
import numpy as np
import shapely as sh
from pyproj import Transformer

from ..survey_tables import rows, save
from . import edges
from .plan import data, root


def bathy(folder):
    tr = Transformer.from_crs(4326, 25831, always_xy=True)
    labels = []
    coast = []
    for k in [0, 1]:
        with zipfile.ZipFile(folder / f"depth{k}.zip") as z:
            raw = z.read(z.namelist()[0])
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            doc = z.read("doc.kml").decode()
        # Some elevations have several separate polylines.
        for part in doc.split("<Placemark")[1:]:
            match = re.search(r"ELEVATION:</td><td>(-?\d+)\s*</td>", part)
            if not match:
                continue
            level = -int(match[1])
            if not 1 <= level <= 10:
                continue
            for txt in re.findall("<coordinates>(.*?)</coordinates>", part, re.DOTALL):
                xy = np.fromstring(txt.strip().replace(",", " "), sep=" ").reshape(
                    -1, 3
                )
                if len(xy) < 2:
                    continue
                coast.append(
                    sh.LineString(np.column_stack(tr.transform(xy[:, 0], xy[:, 1])))
                )
                labels.append(level)
    return sh.STRtree(coast), labels


def gap(g, h):
    # A single direction for the full line, but allow it to switch between products.
    z = edges.sample(g, edges.profiles(h))
    step = z[:, :, 1] - z[:, :, 5]
    return np.maximum((step > 4).sum(1), (step < -4).sum(1))


def shifts(r, indices):
    t = math.radians(float(r["angle"]))
    return [
        (
            799.5 + 4 * (float(r["east"]) - j * math.sin(t)),
            799.5 - 4 * (float(r["north"]) + j * math.cos(t)),
            t,
            6,
        )
        for j in indices
    ]


def image(f):
    im = cv.imread(str(f))
    g = cv.resize(im[:, :, 1], (1600, 1600), interpolation=cv.INTER_LINEAR)
    return cv.GaussianBlur(g, (5, 5), 0.85)


def run(folder, out):
    heads = {
        q["id"]: q for q in rows(root / "data/wake/heads.csv") + rows(out / "heads.csv")
    }
    lines = rows(out / "edges.csv")
    results = []
    tree, labels = bathy(folder)
    assert len(labels) > 0
    ys = ["2023", "2002", "1956"]
    sources = rows(data / "images.csv")
    for k in sorted({q["id"] for q in sources if q["year"] == "1956"}):
        if k.startswith("M0") and k not in ["M033", "M040"]:
            continue
        entries = [q for q in lines if q["id"] == k and int(q["rank"]) <= 5]
        if not entries:
            continue
        yset = ys + [
            y
            for y in ["1984", "2012", "2018", "2021"]
            if any(q["id"] == k and q["year"] == y for q in sources)
        ]
        A = [image(folder / "img" / f"{k}-{y}.jpg") for y in yset]
        masks = edges.zones(*edges.load(folder, k))
        offsets = [0, -12, 12]
        h = np.array([v for q in entries for v in shifts(q, offsets)])
        wet = [edges.sample(m, edges.profiles(h))[:, :, 3].sum(1) >= 15 for m in masks]
        g0 = gap(A[0], h)
        # Allow a common normal shift of up to 1.5 m within each historical photograph.
        hs = np.array(
            [
                v
                for q in entries
                for v in shifts(
                    q,
                    [u + d for u in offsets for d in [-1.5, -1, -0.5, 0, 0.5, 1, 1.5]],
                )
            ]
        )
        vals = {
            y: gap(a, hs).reshape(-1, 7).max(1)
            for y, a in zip(yset[1:], A[1:], strict=True)
        }
        for i, q in enumerate(entries):
            sea = q["mode"] == "sea"
            for j, shift in enumerate(offsets):
                m = i * 3 + j
                depth = dist = ""
                if k.startswith("B") and sea:
                    pt = sh.Point(
                        float(heads[k]["X"]) + (h[m, 0] - 799.5) / 4,
                        float(heads[k]["Y"]) + (799.5 - h[m, 1]) / 4,
                    )
                    t = tree.nearest(pt)
                    dist = round(pt.distance(tree.geometries[t]), 2)
                    depth = labels[t]
                years = ["2002", "1956", "1984", "2012", "2018", "2021"]
                results.append(
                    [
                        k,
                        q["mode"],
                        q["role"],
                        q["rank"],
                        shift,
                        int(wet[int(sea)][m]),
                        depth,
                        dist,
                        g0[m],
                        *[vals[y][m] if y in vals else "" for y in years],
                        min(g0[m], vals["2002"][m], vals["1956"][m]),
                    ]
                )
    save(
        out / "repeat.csv",
        [
            "id",
            "mode",
            "role",
            "rank",
            "shift",
            "eligible",
            "nearest_contour",
            "distance",
            "2023",
            *years,
            "minimum",
        ],
        results,
    )
