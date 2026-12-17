import csv
import hashlib
import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
import rasterio
import requests
from pyproj import Transformer
from rasterio.transform import from_origin
from rasterio.warp import reproject

base = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(base / "src/tides"))
from images import get


def inventory(cache, out):
    sites = []
    meta = []
    for k in ["archeologici", "paesaggistici"]:
        url = (
            requests.Request(
                "GET",
                "https://webgis.regione.sardegna.it/geoserver/ows",
                params={
                    "service": "WFS",
                    "version": "1.0.0",
                    "request": "GetFeature",
                    "typeName": "dbu:rep2017_beni_" + k,
                    "srsName": "EPSG:7791",
                    "cql_filter": "tipologia ILIKE '%NURAG%'",
                    "outputFormat": "application/json",
                },
            )
            .prepare()
            .url
        )
        path = cache / (k + ".json")
        if not path.exists():
            r = requests.get(url, timeout=90)
            r.raise_for_status()
            print(r.content[:400], flush=True)
            r.json()
            path.write_bytes(r.content)
        a = json.loads(path.read_bytes())
        items = a["features"]
        assert len(items) == int(a["totalFeatures"])
        meta.append(
            [
                k,
                len(items),
                hashlib.sha256(
                    json.dumps(items, sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest(),
                url,
            ]
        )
        for f in items:
            g = f["geometry"]
            if g and g["type"] == "MultiPoint":
                x, y = g["coordinates"][0][:2]
                sites.append((x, y, f["id"], f["properties"]["comune"]))
    save(out / "sources.csv", ["layer", "records", "sha256", "url"], meta)
    return sites


def save(path, h, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f, lineterminator=chr(10))
        w.writerow(h)
        w.writerows(rows)


def select(cache, out, land):
    sites = inventory(cache, out)
    sx, sy = np.array([i[:2] for i in sites]).T
    prev = list(csv.DictReader((base / "data/tides/frames.csv").open()))
    old = [(int(r["X"]), int(r["Y"])) for r in prev]
    zones = [
        (a["X"], a["Y"])
        for a in json.load((base / "data/windows.json").open())
        if a["zone"] == 32
    ]
    conv = Transformer.from_crs(4326, 7791, always_xy=True)
    geo = Transformer.from_crs(7791, 4326, always_xy=True)
    selected = []
    for name, lon, lat in [
        ("Alghero", 8.25, 40.62),
        ("Bosa", 8.46, 40.27),
        ("Sinis", 8.426, 40.016),
        ("Gonnesa", 8.397, 39.345),
        ("Teulada", 8.724, 38.94),
        ("Pula", 8.987, 39.027),
        ("Quartu", 9.306, 39.208),
        ("Muravera", 9.577, 39.36),
        ("Barisardo", 9.671, 39.838),
        ("Dorgali", 9.65, 40.289),
        ("Budoni", 9.738, 40.704),
        ("Arzachena", 9.511, 41.089),
        ("Maddalena", 9.40, 41.232),
        ("SantaTeresa", 9.153, 41.215),
        ("Castelsardo", 8.780, 40.929),
        ("Stintino", 8.214, 40.877),
        ("SantAntioco", 8.383, 39.014),
    ]:
        x0, y0 = conv.transform(lon, lat)
        x0 = round(x0 / 800) * 800 - 16000
        y0 = round(y0 / 800) * 800 + 16000
        v = np.zeros((3200, 3200), np.uint8)
        for p in sorted(land.glob("N??E???.tif")):
            with rasterio.open(p) as s:
                reproject(
                    rasterio.band(s, 1),
                    v,
                    dst_transform=from_origin(x0, y0, 10, 10),
                    dst_crs="EPSG:7791",
                    init_dest_nodata=False,
                )
        wet = (v == 80).astype("uint8")
        near = cv.distanceTransform(wet, cv.DIST_L2, 5)
        scores = []
        for a, b in np.ndindex(40, 40):
            x = x0 + 800 * b + 400
            y = y0 - 800 * a - 400
            if any(-500 < x - X < 10740 and -500 < Y - y < 10740 for X, Y in zones):
                continue
            q = np.s_[a * 80 : a * 80 + 80, b * 80 : b * 80 + 80]
            if not 0.27 < wet[q].mean() < 0.96 or (v[q] == 50).sum() > 440:
                continue
            d2 = (sx - x) ** 2 + (sy - y) ** 2
            i = d2.argmin()
            d = round(d2[i] ** 0.5)
            area = int(((near[q] >= 2) & (near[q] <= 16)).sum())
            score = area - 2 * int((v[q] == 50).sum()) - min(2500, d) * 1.6
            scores.append((score, x, y, area, d, i))
        n = 0
        for score, x, y, area, d, i in sorted(scores, reverse=True):
            if any((x - X) ** 2 + (y - Y) ** 2 < 1350**2 for X, Y in old):
                continue
            l, h = geo.transform(x, y)
            old.append((x, y))
            selected.append(
                (
                    f"N{len(selected) + 1:03d}",
                    name,
                    x,
                    y,
                    round(l, 6),
                    round(h, 6),
                    area,
                    d,
                    sites[i][2],
                    sites[i][3],
                )
            )
            n += 1
            if n == 5:
                break
        print(name, n, flush=True)
    save(
        out / "frames.csv",
        [
            "id",
            "region",
            "X",
            "Y",
            "lon",
            "lat",
            "coastal_cells",
            "distance_m",
            "nearest_id",
            "comune",
        ],
        selected,
    )


if __name__ == "__main__":
    mode, folder, target = sys.argv[1:4]
    cache, out = Path(folder), Path(target)
    cache.mkdir(exist_ok=True, parents=True)
    out.mkdir(exist_ok=True, parents=True)
    if mode == "select":
        select(cache, out, Path(sys.argv[4]))
    if mode == "download":
        root = cache / "img"
        jobs = [
            (r["id"], e, int(r["X"]), int(r["Y"]), 800, 2000, root)
            for r in csv.DictReader((out / "frames.csv").open())
            for e in ("coast", "19")
        ]
        get(root, out / "screens.csv", jobs)
