"""Nearest public camera and dive records, protected polygons and map context."""

import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

import requests
from pyproj import Transformer
from shapely import STRtree
from shapely.geometry import LineString, Point, shape

from ..drift.registry import params, url
from ..survey_tables import rows, save
from .fixed import selected
from .plan import root
from .testbed import coordinates


def reaches(out):
    routes = {r["id"]: r for r in rows(out / "routes.csv")}
    for k, r in routes.items():
        x, y, u, v = [int(r[c]) for c in ["X", "Y", "dx", "dy"]]
        yield k, "axis", LineString([(x, y), (x + u, y + v)])
    for q in rows(out / "scores.csv"):
        if selected(q):
            k = q["id"]
            seg = LineString(
                [
                    coordinates(routes[k], int(q["along"]) + d, int(q[c]))
                    for c, d in [("side0", 0), ("side1", 48)]
                ]
            )
            yield k, q["band"] + "/" + q["sign"], seg
    yield "Nozdra", "arc centre", Point(437496, 4838808)


def records(folder, download):
    tr = Transformer.from_crs(4326, 3765, always_xy=True)
    for v in rows(root / "data/prehistory/observations.csv"):
        p = folder / (v["url"].split("habitat_mapping_")[1] + ".zip")
        if not p.exists() and download:
            r = requests.get(v["url"], timeout=120)
            r.raise_for_status()
            p.write_bytes(r.content)
        with zipfile.ZipFile(p) as z:
            raw = z.read("occurrence.txt")
        if hashlib.sha256(raw).hexdigest() != v["sha256"]:
            raise ValueError(p)
        obs = list(
            csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter=chr(9))
        )
        yield (
            v["method"],
            STRtree(
                [
                    Point(
                        tr.transform(
                            float(q["decimalLongitude"]), float(q["decimalLatitude"])
                        )
                    )
                    for q in obs
                ]
            ),
            obs,
        )


def run(folder, out, download=False):
    tables = list(records(folder, download))
    ls = []
    for k, tag, seg in reaches(out):
        for method, tree, obs in tables:
            i = tree.nearest(seg)
            q = obs[i]
            ls.append(
                [
                    k,
                    tag,
                    method,
                    round(tree.geometries[i].distance(seg), 1),
                    q["occurrenceID"],
                    q["scientificName"],
                    q["verbatimDepth"],
                    q["coordinateUncertaintyInMeters"],
                    q["parentEventID"],
                    q["eventID"],
                    q["eventDate"],
                    q["sampleSizeValue"],
                    q["sampleSizeUnit"],
                ]
            )
    save(
        out / "observations.csv",
        [
            "id",
            "part",
            "method",
            "distance_m",
            "source_id",
            "taxon",
            "depth",
            "uncertainty_m",
            "survey",
            "sector",
            "date",
            "sample",
            "unit",
        ],
        ls,
    )


def registry(folder, out):
    p = folder / "areas.json"
    if not p.exists():
        r = requests.get(
            url,
            params=params | {"bbox": "215000,4680000,690000,5070000,EPSG:3765"},
            timeout=90,
        )
        r.raise_for_status()
        p.write_bytes(r.content)
    layer = json.loads(p.read_bytes())
    features = layer["features"]
    if len(features) != int(layer["numberMatched"]) or not layer["crs"]["properties"][
        "name"
    ].endswith(":3765"):
        raise ValueError("Unexpected CRS or incomplete service response")
    tree = STRtree([shape(f["geometry"]) for f in features])
    ids = [f["properties"]["registarski_broj"] for f in features]
    ls = []
    for k, tag, seg in reaches(out):
        nearest = " ".join(sorted({ids[i] for i in tree.query_nearest(seg)}))
        ls.append(
            [
                k,
                tag,
                len(features),
                round(seg.distance(tree.geometries[tree.nearest(seg)]), 1),
                nearest,
            ]
        )
    save(out / "registry.csv", ["id", "part", "features", "distance_m", "nearest"], ls)


if __name__ == "__main__":
    import sys

    folder, out = map(Path, sys.argv[1:])
    if any(p.resolve().is_relative_to(root) for p in [folder, out]):
        raise ValueError("Use external folders")
    registry(folder, out)
