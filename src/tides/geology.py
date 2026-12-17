"""Use the orientation of entire local geological units, including controls far from the pair."""

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import requests
from shapely import get_coordinates
from shapely.geometry import Point, shape


def run(cache, out, download=False):
    x, y = 547702, 4331780
    u = "https://webgis.regione.sardegna.it/geoserver/ows"
    params = {
        "service": "WFS",
        "version": "1.0.0",
        "request": "GetFeature",
        "typeName": "dbu:geologiaareali",
        "srsName": "EPSG:7791",
        "bbox": f"{x - 1800},{y - 1800},{x + 1800},{y + 1800},EPSG:7791",
        "outputFormat": "application/json",
    }
    url = requests.Request("GET", u, params=params).prepare().url
    path = cache / "geologiaareali.json"
    if download and not path.exists():
        r = requests.get(url, timeout=80)
        r.raise_for_status()
        path.write_bytes(r.content)
    layer = json.loads(path.read_bytes())
    assert len(layer["features"]) == int(layer["totalFeatures"])
    with (out / "geosource.csv").open("w", newline="") as dest:
        w = csv.writer(dest)
        w.writerow(["url", "items", "feature_sha256"])
        w.writerow(
            [
                url,
                len(layer["features"]),
                hashlib.sha256(
                    json.dumps(
                        layer["features"], sort_keys=True, separators=(",", ":")
                    ).encode()
                ).hexdigest(),
            ]
        )
    a = []
    for f in layer["features"]:
        p = shape(f["geometry"])
        q = np.array(p.minimum_rotated_rectangle.exterior.coords)
        sides = np.diff(q, axis=0)
        lengths = np.linalg.norm(sides, axis=1)
        v = sides[np.argmax(lengths)]
        t = np.degrees(np.arctan2(-v[1], v[0])) % 180

        def distance(angle, p=p):
            norm = np.array([-np.sin(np.radians(angle)), -np.cos(np.radians(angle))])
            across = (get_coordinates(p) - [x, y]) @ norm
            return max(0, float(across.min()), float(-across.max()))

        a.append(
            [
                f["id"],
                f["properties"]["siglaunita"],
                round(p.distance(Point(x, y)), 2),
                round(float(max(lengths)), 1),
                round(float(min(lengths)), 1),
                round(float(t), 2),
                round(abs(float(t - 63.5 + 90) % 180 - 90), 2),
                round(distance(63.5), 1),
                round(distance(t), 1),
            ]
        )
    with (out / "geology.csv").open("w", newline="") as dest:
        w = csv.writer(dest)
        w.writerow(
            [
                "id",
                "code",
                "distance_m",
                "major_m",
                "minor_m",
                "degrees",
                "difference_deg",
                "gap_along_pair_m",
                "gap_along_rock_m",
            ]
        )
        w.writerows(sorted(a, key=lambda r: r[2]))


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), "--download" in sys.argv)
