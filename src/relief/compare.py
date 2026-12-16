"""Geometric neighbours and repeated short profiles at Lavezzu."""

from check import rows, d, coord
from scipy.spatial import cKDTree
from scan import write
import numpy as np
import sys


def pairs(rows):
    pts = np.array([r[2:4] for r in rows])
    ang = np.array([r[10] for r in rows])
    v = np.stack([np.cos(np.radians(ang)), np.sin(np.radians(ang))], -1)
    length = np.array([r[9] for r in rows])
    out = []
    for i, j in cKDTree(pts).query_pairs(76):
        if rows[i][6] < 9 or rows[j][6] < 9:
            continue
        da = abs((ang[j] - ang[i] + 90) % 180 - 90)
        dz = abs(rows[i][11] - rows[j][11])
        if dz > 0.85 or (da > 5 and da < 83):
            continue
        u = pts[j] - pts[i]
        l = u @ v[i]
        w = u @ v[j]
        perp = abs(u[0] * v[i, 1] - u[1] * v[i, 0])
        if da < 6:
            if perp < 7 or perp > 45 or abs(l) > 0.36 * min(length[i], length[j]):
                continue
            typ = "P"
        else:
            if max(abs(abs(l) - length[i] * 0.5), abs(abs(w) - length[j] * 0.5)) > 7:
                continue
            typ = "L"
        out.append((np.sqrt(rows[i][6] * rows[j][6]), i, j, typ))
    return sorted(out, reverse=True)


def bins():
    key = "1224_6048-20210331-001"
    r = next(r for r in rows("ridges") if r["id"] == key)
    p = [r for r in rows("points") if r["id"] == key]
    c, v = coord(r)
    xy = np.array([[float(r["X"]), float(r["Y"])] for r in p]) - c
    u = xy @ v
    w = xy @ np.array([-v[1], v[0]])
    z = np.array([float(r["z"]) for r in p])
    times = np.array([int(r["gps"]) for r in p])
    limits = np.linspace(-0.45, 0.45, 7) * float(r["length"])
    for g in np.split(np.sort(times), np.where(np.diff(np.sort(times)) > 20)[0] + 1):
        for a, b in zip(limits, limits[1:]):
            good = (times >= g.min()) & (times <= g.max()) & (u >= a) & (u < b)
            bands = [z[good & (abs(w - j) < 0.8)] for j in [-4, 0, 4]]
            med = [round(float(np.median(f)), 3) if len(f) else "" for f in bands]
            margin = round(med[1] - max(med[0], med[2]), 3) if "" not in med else ""
            yield [g.min(), round(a, 2), round(b, 2), *map(len, bands), *med, margin]


if __name__ == "__main__":
    r = [
        [q["file"], q["id"], *[float(x) for x in list(q.values())[2:]]]
        for q in rows("ridges")
    ]
    pp = pairs(r)
    assert [[r[i][1], r[j][1], k, str(round(s, 3))] for s, i, j, k in pp] == [
        list(q.values()) for q in rows("pairs")
    ]
    series = list(bins())
    if "--write" in sys.argv:
        write(
            d / "sixths.csv",
            "gps start end n_minus n_centre n_plus z_minus z_centre z_plus margin",
            series,
        )
    assert [list(q.values()) for q in rows("sixths")] == [
        [str(v) for v in line] for line in series
    ]
    print("Checked", len(pp), "pairs and", len(series), "axis intervals.")
