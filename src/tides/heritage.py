"""Measure distances to the two 2017 regional inventories, keeping names and identifiers."""

import csv
import hashlib
import json
import sys
from pathlib import Path

import requests
from images import rows
from shapely.geometry import Point, shape


def load(k, layer, tiles, cache, download):
    l = [int(a["X"]) for a in tiles]
    m = [int(a["Y"]) for a in tiles]
    z = 2200
    params = {
        "service": "WFS",
        "version": "1.0.0",
        "request": "GetFeature",
        "typeName": "dbu:rep2017_beni_" + layer,
        "srsName": "EPSG:7791",
        "bbox": f"{min(l) - z},{min(m) - z},{max(l) + z},{max(m) + z},EPSG:7791",
        "outputFormat": "application/json",
    }
    u = (
        requests.Request(
            "GET", "https://webgis.regione.sardegna.it/geoserver/ows", params=params
        )
        .prepare()
        .url
    )
    path = cache / (k + "-" + layer + ".json")
    if not path.exists() and download:
        r = requests.get(u, timeout=65)
        r.raise_for_status()
        if r.json()["type"] == "FeatureCollection":
            path.write_bytes(r.content)
    content = json.loads(path.read_bytes())
    features = content["features"]
    assert len(features) == int(content["totalFeatures"])
    sha = hashlib.sha256(
        json.dumps(features, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return [k, layer, len(features), sha, u], features


def run(cache, out, download):
    index = []
    near = []
    cache.mkdir(exist_ok=True, parents=True)
    frames = rows("frames")
    marks = [
        a
        for a in rows("lines")
        if a["rank19"] == a["rank22"] == "1"
        and min(float(a["coast"]), float(a["older"])) > 0
    ]
    marks.extend(
        [
            {"id": k, "X": x, "Y": y}
            for k, x, y in [("S11_F", 450618, 4334710), ("S30_P", 547702, 4331780)]
        ]
    )
    for k in sorted({r["region"] for r in frames}):
        tiles = [r for r in frames if r["region"] == k]
        ids = {a["id"] for a in tiles}
        for layer in ["archeologici", "paesaggistici"]:
            meta, features = load(k, layer, tiles, cache, download)
            print(meta[:3], flush=True)
            index.append(meta)
            for m in marks:
                if m["id"][:3] not in ids:
                    continue
                p = Point(float(m["X"]), float(m["Y"]))
                dd = sorted(
                    (p.distance(shape(f["geometry"])), f["id"], f["properties"])
                    for f in features
                    if f.get("geometry")
                )
                hits = [(d, i, a) for d, i, a in dd if d <= 1500]
                for d, i, a in hits[:4] or [("", "", {})]:
                    near.append(
                        [
                            m["id"],
                            layer,
                            len(hits),
                            round(d, 2) if d != "" else "",
                            i,
                            a.get("denominazi"),
                            a.get("tipologia"),
                        ]
                    )
    for name, keys, rr in [
        ("inventories", "group layer features sha256 url", index),
        ("nearby", "id layer within1500 distance_m feature name kind", near),
    ]:
        with (out / (name + ".csv")).open("w", newline="", encoding="utf8") as f:
            w = csv.writer(f)
            w.writerow(keys.split())
            w.writerows(rr)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), "--download" in sys.argv)
