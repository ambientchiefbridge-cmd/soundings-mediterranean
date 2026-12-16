"""Recheck marine habitat intersections. Each layer can send very large polygons."""

from pathlib import Path
from shapely.geometry import shape
import shapely as sh, numpy as np, requests, json, sys
from check import coord, rows


def hits(k, body, fit):
    c, v = coord(fit)
    axis = c + np.linspace(-0.45, 0.45, 41)[:, None] * float(fit["length"]) * v
    normal = np.array([-v[1], v[0]])
    for feat in json.loads(body)["features"]:
        p = feat["properties"]
        g = shape(feat["geometry"])
        sh.prepare(g)
        counts = []
        for offset in (-12, -4, 0, 4, 12):
            q = axis + offset * normal
            counts.append(int(sh.contains_xy(g, *q.T).sum()))
        if max(counts):
            fields = [
                "biocenose",
                "substrat",
                "method_num",
                "date_supp",
                "validation",
                "method_val",
                "date_val",
            ]
            yield [
                fit["id"],
                k,
                feat["id"],
                *[p.get(field) or "" for field in fields],
                *map(str, counts),
            ]


if __name__ == "__main__":
    cache = Path(sys.argv[1] if len(sys.argv) > 1 else "scratch/habitat")
    cache.mkdir(parents=True, exist_ok=True)
    fits = {r["id"]: r for r in rows("ridges")}
    tags = {r["tag"]: r["id"] for r in rows("photos")}
    for r in rows("maps"):
        k = r["name"]
        f = cache / k
        if not f.exists():
            res = requests.get(r["url"], timeout=180)
            res.raise_for_status()
            f.write_bytes(res.content)
        a = sorted(hits(k, f.read_bytes(), fits[tags[k.split("_")[1]]]))
        b = sorted(list(v.values()) for v in rows("habitat") if v["name"] == k)
        assert a == b, k
        print("Verified", k, len(a))
