"""Relate an unverified terrain sample to a printed shoreline map, surveys and biological observations."""

import hashlib
import json
import math
import sys
from pathlib import Path

import requests
from coasts import scan
from ofb import urls
from pyproj import Transformer

target = (955134, 6223016)


def landmarks(dest):
    # Read tick centres on a rendering of fig. 5-9B at 4 px/pt, cropped at (312,282,530,621) pt.
    x0, x1 = 56, 718
    y0, y1 = 105, 1283
    pts = []
    for mark, u, v in [
        ("B22", 610, 670),
        ("B23", 616, 692),
        ("B24", 622, 716),
        ("B25", 627, 735),
    ]:
        x = 952939 + (u - x0) * 2800 / (x1 - x0)
        y = 6225555 - (v - y0) * 5000 / (y1 - y0)
        pts.append([mark, u, v, round(x), round(y), round(math.dist(target, (x, y)))])
    scan.write(dest / "markers.csv", "marker u v X_approx Y_approx separation_m", pts)


def observations(folder, dest, network):
    folder.mkdir(parents=True, exist_ok=True)
    geturl = next(
        url
        for zone, name, url in urls()
        if zone == "West" and name.endswith("observations_aamp_pt")
    )
    calls = {
        "West": geturl,
        "inat": "https://api.inaturalist.org/v1/observations?swlat=43.056&swlng=6.122&nelat=43.065&nelng=6.133&photos=true&per_page=200",
        "gbif": "https://api.gbif.org/v1/occurrence/search?decimalLongitude=6.122%2C6.133&decimalLatitude=43.056%2C43.065&mediaType=StillImage&limit=300",
    }
    ts = Transformer.from_crs(4326, 2154, always_xy=True)
    meta = []
    out = []
    for k, url in calls.items():
        f = folder / (k + ".json")
        if network and not f.exists():
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()
            f.write_bytes(resp.content)
        j = json.loads(f.read_bytes())
        fs = j["features"] if k == "West" else j["results"]
        meta.append([k, len(fs), hashlib.sha256(f.read_bytes()).hexdigest(), url])
        for feature in fs:
            if k == "West":
                p = feature["properties"]
                key = p["station"]
                mode = p["typ_stat"]
                item = p["obs_subst"]
                xy = feature["geometry"]["coordinates"]
                err = None
            elif k == "inat":
                key = feature["id"]
                mode = "biological observation"
                item = (feature.get("taxon") or {}).get("name")
                xy = ts.transform(*feature["geojson"]["coordinates"])
                err = feature.get("positional_accuracy")
            else:
                key = feature["key"]
                mode = "biological observation"
                item = feature.get("species")
                xy = ts.transform(
                    feature["decimalLongitude"], feature["decimalLatitude"]
                )
                err = feature.get("coordinateUncertaintyInMeters")
            out.append([k, key, mode, item, round(math.dist(target, xy), 1), err])
    scan.write(dest / "collections.csv", "key records sha256 url", meta)
    # Preserve only the closest few plus the nearest explicit diver observation.
    selected = [r for r in sorted(out, key=lambda t: t[4]) if r[4] <= 140]
    selected += sorted([r for r in out if "plong" in r[2].lower()], key=lambda t: t[4])[
        :1
    ]
    scan.write(
        dest / "nearest.csv",
        "source record method subject metres_to_H12 uncertainty_m",
        selected,
    )


if __name__ == "__main__":
    folder, dest = map(Path, sys.argv[1:3])
    landmarks(dest)
    observations(folder, dest, "--download" in sys.argv)
