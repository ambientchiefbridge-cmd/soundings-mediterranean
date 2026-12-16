from collections import Counter

import cv2
import numpy as np
import requests
import shapely as sh

UA = {
    "User-Agent": "Soundings/1.0 (+https://github.com/ambientchiefbridge-cmd/soundings-mediterranean)"
}


def compare(cells, r, rows, tree, features):
    """Contrast each centre with up to 64 nearby cells on similar display colours."""
    red = cells[:, :, 2].astype("int16")
    valid = cells[:, :, 3] > 0
    interior = (
        cv2.erode(np.uint8(valid & (red <= 191)), np.ones((21, 21), np.uint8)) > 0
    )
    mask = (red >= 72) & (red <= 189) & valid & interior
    rng = np.random.default_rng(int(r["id"][1:]) + 1945)
    for v in rows:
        x, y = v["x"], v["y"]
        dx, dy = rng.integers(-250, 251, (2, 8192))
        t = dx * dx + dy * dy
        u = x + dx
        w = y + dy
        idx = (
            (t >= 70**2) & (t <= 250**2) & (u >= 0) & (w >= 0) & (u < 3000) & (w < 3000)
        )
        u, w = u[idx], w[idx]
        j = (mask[w, u]) & (np.abs(red[w, u] - red[y, x]) <= 3)
        a = np.unique(np.c_[u[j], w[j]], axis=0, return_index=True)[1]
        q = np.sort(a)[:64]
        pts = sh.points(
            r["X"] - 1500 + np.r_[x, u[j][q]] + 0.5,
            r["Y"] + 1500 - np.r_[y, w[j][q]] - 0.5,
        )
        ids = tree.nearest(pts)
        near = tree.geometries.take(ids)
        inside = sh.covers(near, pts)
        yield dict(
            id=v["id"],
            code=features[ids[0]]["properties"]["CODI_FONS"],
            polygon=features[ids[0]]["properties"]["ID"],
            distance_m=round(float(sh.distance(near[0], pts[0])), 3),
            inside=int(inside[0]),
            controls=len(q),
            covered=int(inside[1:].sum()),
        )


def tree_data(d):
    f = d["features"]
    assert len(f) == int(d["totalFeatures"])
    t = sh.STRtree([sh.geometry.shape(k["geometry"]) for k in f])
    return t, f


def stats(out):
    usable = [a for a in out if int(a["controls"]) >= 16]
    print("Inside class 7", sum(int(x["inside"]) for x in out), "/", len(out))
    print(
        "Matched",
        len(usable),
        "inside",
        sum(int(a["inside"]) for a in usable),
        "control mean",
        np.mean([int(a["covered"]) / int(a["controls"]) for a in usable]),
        "controls",
        sum(int(x["controls"]) for x in usable),
    )
    print("Inside by code", Counter(x["code"] for x in out if int(x["inside"])))


def intersect(k, url, x, y):
    r = requests.get(
        url,
        headers={
            "User-Agent": "Soundings/1.0 (+https://github.com/ambientchiefbridge-cmd/soundings-mediterranean)"
        },
        timeout=90,
    )
    v = r.json()["features"]
    p = sh.geometry.Point(x, y)
    out = []
    for a in v:
        geom = sh.geometry.shape(a["geometry"])
        pr = a["properties"]
        d = geom.distance(p)
        item = dict(
            id=pr.get("ID"),
            distance_m=round(d, 3),
            covers=geom.covers(p),
            bottom=pr.get("DES_FONS", pr.get("NOM_LPRE3")),
            area=pr.get("AREA_M2"),
            bbox=[round(u, 2) for u in geom.bounds],
        )
        out.append(item)
    if len(v) == 80:
        raise ValueError("bbox saturated")
    return dict(
        key=k, x=x, y=y, url=r.url, match=sorted(out, key=lambda z: z["distance_m"])
    )
