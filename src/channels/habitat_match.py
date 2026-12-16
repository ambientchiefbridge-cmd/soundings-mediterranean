"""Intersect each fitted top and its first 40 m of relief with mapped habitat."""

import hashlib
import json
import math
import sys
from pathlib import Path

import requests
from paths import rows, scan
from shapely.geometry import LineString, Point, shape


def run(folder, dest, manifest, download=False):
    folder.mkdir(parents=True, exist_ok=True)
    layers = {}
    for r in rows(manifest):
        p = folder / r["name"]
        if not p.exists() and download:
            assert r["url"].startswith("https://wxs.ofb.fr/")
            response = requests.get(r["url"], timeout=100)
            response.raise_for_status()
            p.write_bytes(response.content)
        if hashlib.sha256(p.read_bytes()).hexdigest() != r["sha256"]:
            print("Live response changed", p.name)
        layers[(p.name[0], r["layer"])] = [
            (shape(f["geometry"]), f["properties"])
            for f in json.loads(p.read_bytes())["features"]
        ]
    out = []
    samples = []
    for r in rows(dest / "follow.csv"):
        key = r["id"]
        k = "A" if key == "E" else key
        x, y = int(r["X"]), int(r["Y"])
        a = math.radians(int(r["bearing"]))
        r0 = int(r["radius"])
        top = Point(x, y).buffer(r0, quad_segs=64)
        line = LineString(
            [(x + math.cos(a) * d, y + math.sin(a) * d) for d in (r0, r0 + 40)]
        )
        for g, p in layers[k, "cover"]:
            ar = g.intersection(top).area / top.area
            le = g.intersection(line).length / 40
            if ar > 0 or le > 0:
                out.append(
                    [
                        key,
                        p["cod_site"],
                        p["tid"],
                        p.get("cod_ch2004"),
                        p.get("lib_eunis"),
                        p.get("method_num"),
                        p.get("date_supp"),
                        p.get("validation"),
                        round(ar, 4),
                        round(le, 4),
                    ]
                )
        for g, p in layers[k, "station"]:
            samples.append(
                [
                    key,
                    p["station"],
                    round(g.distance(Point(x, y)), 2),
                    round(g.distance(line), 2),
                    p["date_obs"],
                    p["typ_stat"],
                    (p.get("obs_subst") or "").strip(),
                    (p.get("obs_flore") or "").strip(),
                ]
            )
    scan.write(
        dest / "habitat.csv",
        "id site tid code description method year validation fraction_disk fraction_spur",
        out,
    )
    scan.write(
        dest / "stations.csv",
        "id station centre_m spur_m date type substrate plants",
        sorted(samples, key=lambda j: (j[0], j[2])),
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), download="--download" in sys.argv)
