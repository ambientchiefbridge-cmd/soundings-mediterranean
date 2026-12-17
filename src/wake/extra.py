"""Additional dates for 12 selected headlands. Geometry stays fixed."""

import math

import cv2 as cv
import numpy as np

from ..survey_tables import rows, save
from .plan import data
from .screen import grid, photos, response

years = ["1984", "2012", "2018", "2021"]


def run(folder, out):
    keys = sorted({q["id"] for q in rows(data / "images.csv") if q["year"] == "1984"})
    result = []
    for k in keys:
        z, land, water = photos(folder, k)
        extra = []
        for y in years:
            im = cv.imread(str(folder / f"{k}-{y}.jpg"))[:, :, 1]
            extra.append(cv.GaussianBlur(im.astype("float32"), (7, 7), 1.15))
        a = np.concatenate([z[:3], np.array(extra)])
        for r in rows(out / "scores.csv"):
            if r["id"] != k or not r["east"]:
                continue
            mask = (~land & water) if r["role"] in ("shallow", "deeper") else land
            e, n, t = [float(r[i]) for i in ["east", "north", "angle"]]
            c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
            shifts = [0, -21, -15, -9, 9, 15, 21]
            x, y = grid([(e - j * s, n + j * c, t, 0) for j in shifts])
            ok = mask[y, x].all(axis=2)
            gap = response(a[:, y, x])
            pos = (gap > 4) & ok
            neg = (gap < -4) & ok
            support = np.where(
                (pos.sum(axis=2) >= neg.sum(axis=2))[:, :, None], pos, neg
            )
            for i, j in enumerate(shifts):
                result.append(
                    [
                        k,
                        r["role"],
                        j,
                        int(ok[i].sum()),
                        *[int(v) for v in support[:, i].sum(axis=1)],
                        int(support[:3, i].all(axis=0).sum()),
                        int(support[3:, i].all(axis=0).sum()),
                        int(support[:, i].all(axis=0).sum()),
                    ]
                )
    save(
        out / "extra.csv",
        [
            "id",
            "role",
            "shift",
            "usable",
            "2023",
            "2002",
            "1956",
            *years,
            "initial",
            "more",
            "common",
        ],
        result,
    )
