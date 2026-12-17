"""Optional live cross-sections through the Croatian marine habitat map."""

import json
import sys
from pathlib import Path

import requests
from shapely.geometry import LineString, box, shape

from .plan import data, root, rows, save
from .testbed import coordinates


def source(k, folder, route):
    x = int(route["X"]) + int(route["dx"]) // 2
    y = int(route["Y"]) + int(route["dy"]) // 2
    bounds = (
        (364200, 4892900, 364980, 4893550)
        if k == "J009"
        else (x - 250, y - 250, x + 250, y + 250)
    )
    req = requests.Request(
        "GET",
        "https://services.bioportal.hr/wfs",
        params={
            "service": "WFS",
            "version": "1.0.0",
            "request": "GetFeature",
            "typeName": "dzzpnpis:morska_stanista_p_1_1",
            "outputFormat": "application/json",
            "srsName": "EPSG:3765",
            "bbox": ",".join(map(str, bounds)) + ",EPSG:3765",
        },
    ).prepare()
    p = folder / (k + "hab.json")
    if not p.exists():
        r = requests.get(req.url, timeout=90)
        r.raise_for_status()
        p.write_bytes(r.content)
    obj = json.loads(p.read_bytes())
    if int(obj["numberMatched"]) != len(obj["features"]) or not obj["crs"][
        "properties"
    ]["name"].endswith(":3765"):
        raise ValueError(k)
    return req.url, [
        (shape(v["geometry"]).intersection(box(*bounds)), v["properties"])
        for v in obj["features"]
    ]


def run(folder, out):
    result = []
    routes = {v["id"]: v for v in rows(data / "routes.csv")}
    for k, band, sign in [
        ("J009", "60", None),
        ("J041", "-60", "-1"),
        ("J070", "0", "1"),
        ("J080", "0", "1"),
    ]:
        q = next(
            r
            for r in rows(data / ("longer.csv" if sign is None else "scores.csv"))
            if r["id"] == k and r["band"] == band and r.get("sign") == sign
        )
        route = routes[k]
        url, features = source(k, folder, route)
        for s in [-28, -14, 0, 14, 28]:
            seg = LineString(
                [
                    coordinates(route, int(q["along"]) + i, int(q[c]) + s)
                    for i, c in [(0, "side0"), (96 if sign is None else 48, "side1")]
                ]
            )
            for g, v in sorted(features, key=lambda a: a[1]["ogc_fid"]):
                length = g.intersection(seg).length
                if length > 0.01:
                    result.append(
                        [
                            k,
                            s,
                            round(seg.length, 2),
                            round(length, 2),
                            v["ogc_fid"],
                            v["metoda"],
                            v["mnks_kod"],
                            v["izvorno_m"],
                            url,
                        ]
                    )
    save(
        out / "sections.csv",
        [
            "id",
            "offset",
            "total_m",
            "length_m",
            "fid",
            "method",
            "code",
            "scale",
            "url",
        ],
        result,
    )


if __name__ == "__main__":
    folder, out = map(Path, sys.argv[1:])
    if any(p.resolve().is_relative_to(root) for p in [folder, out]):
        raise ValueError("Use external directories")
    run(folder, out)
