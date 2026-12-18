"""Intersections with marine maps and stricter controlled tests at the known locations."""

import math

import cv2 as cv
import numpy as np
import shapely as sh
from pyproj import Transformer

from ..survey_tables import rows, save
from ..wake import screen
from ..wake.habitat import read_polygons
from . import edges, repeat


def substrate(folder, out):
    heads = {r["id"]: r for r in rows(out / "heads.csv")}
    xy = []
    keys = []
    for q in rows(out / "edges.csv"):
        k = q["id"]
        if not k.startswith("B") or q["mode"] != "sea" or int(q["rank"]) > 5:
            continue
        x = int(heads[k]["X"]) + float(q["east"])
        y = int(heads[k]["Y"]) + float(q["north"])
        t = math.radians(float(q["angle"]))
        c, s = math.cos(t), math.sin(t)
        for d in (0, -12, 12):
            keys.extend([(k, q["role"], q["rank"], d)] * 7)
            xy.extend((x + j * c - d * s, y + j * s + d * c) for j in range(-3, 4))
    tr = Transformer.from_crs(25831, 4326, always_xy=True)
    pts = sh.points(*tr.transform(*np.array(xy).T))
    tree = sh.STRtree(pts)
    labels = [set() for _ in keys]
    for i in range(11, 16):
        for name, g in read_polygons(folder / f"rock{i}.zip"):
            idx = tree.query(g)
            if not len(idx):
                continue
            for j in idx[sh.covers(g, pts[idx])]:
                labels[j].add(name)
    counts = {}
    for key, label in zip(keys, labels, strict=True):
        row = (*key, " | ".join(sorted(label)))
        counts[row] = counts.get(row, 0) + 1
    save(
        out / "bottom.csv",
        ["id", "role", "rank", "shift", "label", "n"],
        ([*k, n] for k, n in sorted(counts.items())),
    )


def tests(folder, out):
    result = []
    for q in rows(out / "edges.csv"):
        k = q["id"]
        if (
            k not in ["A025", "M033", "M040", "Morell"]
            or q["mode"] != "land"
            or q["role"] != "head"
            or int(q["rank"]) > 5
        ):
            continue
        u, v, t = map(float, [q["east"], q["north"], q["angle"]])
        z, land, _ = screen.photos(folder / "img", k)
        a, b = screen.grid([(u, v, t, 0)])
        mask = land[b, a].all(2)
        raw = screen.response(z[:3, b, a])
        sign = np.where(((raw > 4) & mask).sum(2) >= ((raw < -4) & mask).sum(2), 1, -1)
        shared = (((raw * sign[:, :, None]) > 4) & mask).all(0).sum()
        im, relief = edges.load(folder, k)
        mesh = edges.profiles(np.array(repeat.shifts(q, [0])))
        bare = (
            edges.sample(np.uint8(land.repeat(2, 0).repeat(2, 1)), mesh)[0, :, 3]
        ).sum()
        old = cv.erode(
            np.uint8(land.repeat(2, 0).repeat(2, 1)), np.ones((21, 21), "uint8")
        )
        strict = edges.sample(old, mesh)[0, :, 3].sum()
        revised = edges.sample(edges.zones(im, relief)[0], mesh)[0, :, 3].sum()
        tight = [
            repeat.gap(
                repeat.image(folder / "img" / f"{k}-{year}.jpg"),
                np.array(repeat.shifts(q, [0])),
            )[0]
            for year in (2023, 2002, 1956)
        ]
        result.append(
            [
                k,
                q["rank"],
                int(mask.sum()),
                int(shared),
                int(bare),
                int(strict),
                int(revised),
                *tight,
            ]
        )
    save(
        out / "ablation.csv",
        [
            "id",
            "rank",
            "usable16",
            "joint16",
            "land6",
            "eroded6",
            "repaired6",
            "fixed2023",
            "fixed2002",
            "fixed1956",
        ],
        result,
    )
