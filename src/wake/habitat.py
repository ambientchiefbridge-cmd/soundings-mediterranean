"""Test map labels on shallow and comparison lines without redistributing source polygons."""

import io
import math
import re
import zipfile

import numpy as np
import shapely as sh
from pyproj import Transformer

from ..survey_tables import rows, save


def read_polygons(file):
    with zipfile.ZipFile(file) as z:
        raw = z.read(z.namelist()[0])
    with zipfile.ZipFile(io.BytesIO(raw)) as k:
        doc = k.read("doc.kml").decode()
    for match in re.finditer(r"<Placemark[^>]*>(.*?)</Placemark>", doc, re.DOTALL):
        tag = match.group(1)
        name = re.search("<name>(.*?)</name>", tag)[1]
        for g in re.finditer("<Polygon>(.*?)</Polygon>", tag, re.DOTALL):
            rings = []
            for c in re.findall("<coordinates>(.*?)</coordinates>", g[1], re.DOTALL):
                xy = np.fromstring(c.strip().replace(",", " "), sep=" ").reshape(-1, 3)
                if len(xy) >= 3:
                    rings.append(xy[:, :2])
            if rings:
                yield name, sh.Polygon(rings[0], rings[1:])


def sample(out):
    tr = Transformer.from_crs(25831, 4326, always_xy=True)
    heads = {q["id"]: q for q in rows(out / "heads.csv")}
    for q in rows(out / "scores.csv"):
        if q["role"] not in ["shallow", "deeper"] or not q["east"]:
            continue
        k = q["id"]
        x = int(heads[k]["X"]) + float(q["east"])
        y = int(heads[k]["Y"]) + float(q["north"])
        t = math.radians(float(q["angle"]))
        c, s = math.cos(t), math.sin(t)
        for shift in [-6, -3, 0, 3, 6]:
            for pos in range(-8, 9):
                yield (
                    (k, q["role"], shift, pos),
                    tr.transform(x + pos * c - shift * s, y + pos * s + shift * c),
                )


def run(folder, out):
    keys, xy = zip(*sample(out), strict=True)
    points = sh.points(xy)
    tree = sh.STRtree(points)
    result = []
    for theme, files in [("community", [22, 23, 24]), ("bottom", [26, 27, 28])]:
        labels = [set() for _ in keys]
        for i in files:
            for name, g in read_polygons(folder / f"marine{i}.zip"):
                idx = tree.query(g)
                if not len(idx):
                    continue
                for j in idx[sh.covers(g, points[idx])]:
                    labels[j].add(name)
        combined = {}
        for key, label in zip(keys, labels, strict=True):
            row = (*key[:3], theme, " | ".join(sorted(label)))
            combined[row] = combined.get(row, 0) + 1
        result.extend([*q, n] for q, n in sorted(combined.items()))
    save(
        out / "labels.csv",
        ["id", "role", "shift", "theme", "label", "stations"],
        result,
    )
