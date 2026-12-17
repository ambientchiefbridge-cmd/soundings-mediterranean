"""Compare the separate point habitat layer against the original J041 test strips."""

import hashlib
import json
import math

import numpy as np
import requests
import shapely as sh

from ..spans import testbed as t
from ..survey_tables import rows, save
from .plan import data, root


def parsed(raw):
    response = json.loads(raw)
    pts = response["features"]
    assert response["numberMatched"] == len(pts) == response["numberReturned"]
    return sorted(pts, key=lambda q: q["id"])


def digest(points):
    return hashlib.sha256(
        json.dumps(points, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def run(folder, out, download=False):
    q = rows(data / "bioportal.csv")[0]
    f = folder / "points.json"
    if not f.exists() and download:
        response = requests.get(q["url"], timeout=60)
        response.raise_for_status()
        if digest(parsed(response.content)) != q["features_sha256"]:
            raise ValueError("Changed WFS")
        f.write_bytes(response.content)
    pts = parsed(f.read_bytes())
    assert digest(pts) == q["features_sha256"]
    geo = np.array([sh.geometry.shape(p["geometry"]) for p in pts])
    pos = np.array([p["properties"]["mnks_kod"] == "G.3.5.1." for p in pts])
    r = next(q for q in rows(root / "data/spans/routes.csv") if q["id"] == "J041")
    length = int(math.hypot(int(r["dx"]), int(r["dy"])))
    seq = [
        t.raster(root / "figures/spans" / f"J041-{yr}.jpg", r, length) for yr in t.years
    ]
    u, v = t.lattice(length)
    lines = []
    totals = []
    for b in t.bands:
        a, z = [
            np.column_stack(t.coordinates(r, u[:, i], v[:, i] + b - 160))
            for i in [0, -1]
        ]
        seg = sh.linestrings(np.stack([a, z], axis=1))
        dist = np.min(sh.distance(seg[:, None], geo[pos]), axis=1)
        for sign in [1, -1]:
            g = np.minimum.reduce(
                [
                    np.stack([t.contrast(m, u, v + b, w, sign) for w in t.widths])
                    for m in seq
                ]
            )
            rank = np.partition(g, t.n - t.need, axis=2)[:, :, t.n - t.need]
            ix = int(rank.argmax()) % len(u)
            for name, mask in [
                ("eligible", np.isfinite(rank).any(axis=0)),
                ("passed", (rank > 2).any(axis=0)),
            ]:
                totals.append(
                    [
                        b,
                        sign,
                        name,
                        len(u),
                        mask.sum(),
                        *[int((mask & (dist <= d)).sum()) for d in (1, 5, 10, 20)],
                    ]
                )
            for j in sh.distance(seg[ix], geo).argsort():
                p = pts[j]["properties"]
                lines.append(
                    [
                        b,
                        sign,
                        p["ogc_fid"],
                        p["id"],
                        p["metoda"],
                        p["mnks_kod"],
                        round(seg[ix].distance(geo[j]), 3),
                        round(sh.Point(a[ix]).distance(geo[j]), 3),
                        round(sh.Point(z[ix]).distance(geo[j]), 3),
                    ]
                )
    save(
        out / "distances.csv",
        [
            "band",
            "sign",
            "fid",
            "source_id",
            "method",
            "code",
            "distance",
            "start",
            "end",
        ],
        lines,
    )
    save(
        out / "proximity.csv",
        [
            "band",
            "sign",
            "set",
            "tested",
            "geometries",
            "within1",
            "within5",
            "within10",
            "within20",
        ],
        totals,
    )
