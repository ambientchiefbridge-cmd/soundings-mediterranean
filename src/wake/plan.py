"""Select bottlenecks on Menorca's mainland coastline before reading the photos."""

import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
from scipy.spatial import cKDTree
from shapely.geometry import MultiLineString, box

from ..survey_tables import save

root = Path(__file__).resolve().parents[2]
data = root / "data/wake"


def shores(path):
    response = json.loads(path.read_bytes())
    if response.get("exceededTransferLimit"):
        raise ValueError(path)
    lines = MultiLineString(
        [v for q in response["features"] for v in q["geometry"]["paths"]]
    )
    return sorted(sh.line_merge(lines).geoms, key=lambda v: -v.length)[:2]


def proposals(path, *, coasts=None):
    if coasts is None:
        coasts = [
            (line, sh.Polygon(line.coords).exterior.is_ccw) for line in shores(path)
        ]
    for line, reverse in coasts:
        pts = sh.get_coordinates(line)
        steps = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        a = np.column_stack(
            [np.interp(np.arange(0, line.length, 5), steps, c) for c in pts.T]
        )
        if reverse:
            a = a[::-1].copy()
        pairs = cKDTree(a).query_pairs(85, output_type="ndarray")
        step = pairs[:, 1] - pairs[:, 0]
        pairs = pairs[(step >= 32) & (step <= 225)]
        # Close the local coastal arc by its chord. A clockwise cap points out to sea.
        x, y = a.T
        s = np.r_[0, np.cumsum(np.diff(x) * y[:-1] - np.diff(y) * x[:-1])]
        i, j = pairs.T
        area = (s[j] - s[i] + x[i] * y[j] - y[i] * x[j]) / 2
        w = np.linalg.norm(a[j] - a[i], axis=1)
        pool = (area > 1400) & (area < 41000) & (w >= 14) & (area > 1.1 * w**2)
        for (u, v), width, size in zip(pairs[pool], w[pool], area[pool], strict=True):
            c = (a[u] + a[v]) / 2
            cross = (a[v] - a[u]) / width
            forward = np.array([-cross[1], cross[0]])
            proj = (a[u : v + 1] - c) @ forward
            reach = proj.max()
            if reach < 56 or reach > 320 or proj.min() < -6:
                continue
            if u < 6 or v + 6 >= len(a):
                continue
            back = (a[[u - 6, v + 6]] - c) @ forward
            if np.max(back) > 0 or np.mean(back) > -9:
                continue
            yield (
                round(c[0]),
                round(c[1]),
                round(math.degrees(math.atan2(forward[1], forward[0])), 3),
                round(width, 1),
                round(size),
                round(reach, 1),
                round(math.sqrt(size) / width, 4),
            )


def run(path, out):
    proposals_all = sorted(proposals(path), key=lambda d: (-d[-1], d[0], d[1]))
    prev = [
        box(q["X"], q["Y"] - 10240, q["X"] + 10240, q["Y"])
        for q in json.loads((root / "data/windows.json").read_bytes())
        if q["zone"] == 31
    ]
    selected = []
    for r in proposals_all:
        x, y = r[:2]
        if any(math.hypot(x - v[1], y - v[2]) < 380 for v in selected):
            continue
        b = box(x - 200, y - 200, x + 200, y + 200)
        gap = min(b.distance(q) for q in prev)
        selected.append([f"M{len(selected) + 1:03}", *r, round(gap), int(gap >= 100)])
    print(len(proposals_all), len(selected), sum(q[-1] for q in selected), flush=True)
    save(
        out / "heads.csv",
        ["id", "X", "Y", "angle", "width", "area", "reach", "ratio", "gap", "fresh"],
        selected,
    )
    save(
        out / "counts.csv",
        ["eligible_chords", "heads", "outside"],
        [[len(proposals_all), len(selected), sum(q[-1] for q in selected)]],
    )
