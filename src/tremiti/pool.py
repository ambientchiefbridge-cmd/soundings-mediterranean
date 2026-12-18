"""Independent window selected from a 1974 cavers' report. Reuse fixed photometric rules."""

import cv2 as cv
import numpy as np

from ..survey_tables import save
from . import openings as o


def run(folder):
    imgs = [cv.imread(str(folder / f"p{yr}.jpg")) for yr in (2012, 2006, 2000, 1994)]
    assert np.min(imgs[3]) == 255
    masks = [o.water(a) for a in imgs[:3]]
    fields = [o.field(a) for a in imgs[:3]]
    dist = o.coast(masks)
    land = o.coast([~m for m in masks])
    n, selected = o.scan(fields[0], dist, land)
    out = []
    for rank, (u, v, r) in enumerate(selected, 1):
        for shift, (x, y) in enumerate(o.shifts(u, v, 71)):
            vals = [o.number(o.ring(t, x, y, r)) for t in fields]
            ok = dist[y, x] < 130 and land[y, x] < 30 and "" not in vals[1:]
            out.append([n, rank, shift, x, y, r, *vals, int(ok)])
    save(
        folder / "pool.csv",
        [
            "tests",
            "rank",
            "shift",
            "col",
            "row",
            "radius_px",
            "p2012",
            "p2006",
            "p2000",
            "usable",
        ],
        out,
    )
