"""Intersect whole test spans with the public Croatian archaeological protection layer."""

import argparse
import json
import math
from pathlib import Path

import requests
from shapely import STRtree
from shapely.geometry import LineString, Point, shape

from ..survey_tables import save
from .plan import root
from .run import read

url = "https://geoportal.kulturnadobra.hr/servisi/grafika/ProtectedSites/wfs"
params = {
    "service": "WFS",
    "request": "GetFeature",
    "version": "2.0.0",
    "typeNames": "RKD_MK_INSPIRE:PS.ProtectedSitesArchaeological",
    "srsName": "EPSG:3765",
    "bbox": "401000,4700000,615000,4890000,EPSG:3765",
    "outputFormat": "application/json",
}


def span(q):
    x, y = float(q["X"]), float(q["Y"])
    a = math.radians(float(q["angle"]))
    offsets = (0, 30) if "style" in q else (-40, 40)
    return LineString([(x + d * math.cos(a), y - d * math.sin(a)) for d in offsets])


def measure(data):
    features = data["features"]
    if len(features) != int(data["numberMatched"]) or not data["crs"]["properties"][
        "name"
    ].endswith(":3765"):
        raise ValueError("Incomplete or reprojected response")
    tree = STRtree([shape(f["geometry"]) for f in features])
    ids = [f["properties"]["registarski_broj"] for f in features]
    subs = {r["id"] for r in read("detail")}
    records = [
        (r["id"], span(r))
        for r in read("segments") + read("shoals")
        if r["id"] in subs | {"Soline_b01", "D28_b01", "Pasman_r01"}
    ]
    # Nominal arc centre in the earlier 380 m aerial frame.
    records.append(("Nozdra", Point(437496, 4838808)))
    result = []
    for k, geom in records:
        distance = geom.distance(tree.geometries[tree.nearest(geom)])
        hit = sorted({ids[j] for j in tree.query(geom, predicate="intersects")})
        nearest = sorted({ids[j] for j in tree.query_nearest(geom)})
        result.append(
            [
                k,
                len(features),
                len(hit),
                " ".join(hit),
                round(distance, 1),
                " ".join(nearest),
            ]
        )
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    if any(
        path.resolve().is_relative_to(root.resolve())
        for path in (args.cache, args.output)
    ):
        p.error("Keep the raw service response and results outside the checkout")
    if not args.cache.is_file():
        r = requests.get(url, params=params, timeout=90)
        r.raise_for_status()
        args.cache.write_bytes(r.content)
    result = measure(json.loads(args.cache.read_bytes()))
    save(
        args.output,
        ["id", "features", "overlaps", "overlap_ids", "nearest_m", "nearest_ids"],
        result,
    )
    print(
        "Compared", len(result), "test locations with", result[0][1], "public polygons."
    )


if __name__ == "__main__":
    main()
