"""Optional refresh of CAST catalogue intersections. Writes a comparison in scratch."""

import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

import requests
from shapely import STRtree
from shapely.geometry import Point, shape

base = Path(__file__).resolve().parents[1]
out = base / "scratch"
out.mkdir(exist_ok=True)
response = requests.get(
    "https://corona.cast.uark.edu/corona/get_raster_names", timeout=90
)
response.raise_for_status()
print("Current catalogue", hashlib.sha256(response.content).hexdigest())
catalogue = response.json()
items = json.loads(
    (base / "docs/data.js")
    .read_text(encoding="utf-8-sig")
    .split("=", 1)[1]
    .strip()
    .rstrip(";")
)["items"]
frames = []
for batch in catalogue.values():
    date = (
        datetime.strptime(batch["label"].split("(")[1].strip(")"), "%b %d, %Y")
        .date()
        .isoformat()
    )
    for f in batch["images"]:
        box = f["extent"]
        if (
            box["maxx"] > -9
            and box["minx"] < 40
            and box["maxy"] > 28
            and box["miny"] < 49
        ):
            frames.append((f["label"], date, shape(json.loads(f["polygon"])).buffer(0)))
index = STRtree([f[2] for f in frames])
target = out / "corona-coverage.csv"
with target.open("w", encoding="utf-8", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["id", "shortlist", "frames", "dates", "labels"])
    for r in items:
        hits = [
            frames[i]
            for i in index.query(Point(r["lon"], r["lat"]), predicate="intersects")
        ]
        writer.writerow(
            [
                r["id"],
                int(bool(r.get("short"))),
                len(hits),
                "|".join(sorted({j[1] for j in hits})),
                "|".join(sorted(j[0] for j in hits)),
            ]
        )
print(
    "Same rows as release",
    target.read_text() == (base / "data" / target.name).read_text(),
)
