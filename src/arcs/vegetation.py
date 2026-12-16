"""Map the measured rim and compare against the OFB Posidonia layer."""

import hashlib
import sys
from pathlib import Path

import requests
import shapely as sh
from rings import ref, rows, scan


def run(cache, dest, download=False):
    cache.mkdir(parents=True, exist_ok=True)
    tracks = {a["id"]: a for a in rows(ref / "targets.csv")}
    cover = []
    for r in rows(ref / "habitat_queries.csv"):
        t = tracks[r["id"]]
        x, y, rad = [int(t[k]) for k in ("X", "Y", "radius")]
        path = cache / r["name"]
        if download and not path.exists():
            assert r["url"].startswith("https://wxs.ofb.fr/geoserver/habitat/ows?")
            reply = requests.get(r["url"], timeout=150)
            reply.raise_for_status()
            path.write_bytes(reply.content)
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != r["sha256"]:
            print("Changed response", r["id"])
        point = sh.Point(x, y)
        rim = point.buffer(rad, quad_segs=96).exterior
        disk = point.buffer(rad, quad_segs=96)
        box = point.buffer(rad * 3, quad_segs=96)
        fc = sh.from_geojson(content)
        pieces = []
        for geom in fc.geoms:
            if geom.intersects(box):
                cut = sh.clip_by_rect(geom, x - 60, y - 60, x + 60, y + 60)
                if not cut.is_valid:
                    cut = sh.make_valid(cut)
                pieces.append(cut)
        area = sh.union_all(pieces)
        scores = [
            round(float(area.intersection(g).area / g.area), 4) for g in (disk, box)
        ]
        cover.append(
            [
                r["id"],
                len(fc.geoms),
                int(point.intersects(area)),
                round(float(rim.intersection(area).length / rim.length), 4),
                *scores,
            ]
        )
        print(cover[-1], flush=True)
    scan.write(
        dest / "seagrass.csv",
        "id features centre fraction_rim fraction_disk fraction_3r",
        cover,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
