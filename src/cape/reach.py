"""How often can a high-scoring triplet be put near the reported 50 m reach?"""

import json
import sys
from pathlib import Path

import cv2 as cv
from groups import groups
from network import inspect
from rings import prep, test
from shapely.geometry import Point, shape
from shapely.ops import unary_union

from strip import rows, save


def run(cache, out):
    fs = json.loads(next((cache / "ground").glob("ferrato-dbgt*.json")).read_bytes())[
        "features"
    ]
    coast = unary_union([shape(q["geometry"]) for q in fs])
    named = unary_union(
        [shape(q["geometry"]) for q in fs if q["properties"]["nome"] == "CALA SA FIGU"]
    )
    frame = next(r for r in rows(out / "frames.csv") if r["id"] == "C34")
    images, mask = prep(cache / "img", "C34", ["coast", "19", "06"], 960)
    found, _ = test(images, mask, False)
    from groups import shortlist

    pool = shortlist(found)

    def point(q):
        return Point(
            int(frame["X"]) + (q[3] - 479.5) * 0.5,
            int(frame["Y"]) - (q[4] - 479.5) * 0.5,
        )

    R = []
    sets = sorted(groups(pool), reverse=True)
    for i, (floor, total, triplet) in enumerate(sets):
        pts = [point(q) for q in triplet]
        dist = [p.distance(named) for p in pts]
        rocks = [p.distance(coast) for p in pts]
        R.append(
            [
                i + 1,
                round(floor, 4),
                *[round(t, 2) for t in dist + rocks],
                int(all(40 <= s <= 60 for s in dist)),
                int(max(dist) <= 50),
            ]
        )
    save(
        out / "reach.csv",
        [
            "rank",
            "grade_min",
            "named_a",
            "named_b",
            "named_c",
            "nearest_a",
            "nearest_b",
            "nearest_c",
            "all_40_60",
            "all_within_50",
        ],
        R,
    )
    triple = sets[0][2]
    ref = [q for q in rows(out / "members.csv") if q["id"] == "C34"]
    assert [(r[3], r[4]) for r in triple] == [
        (int(r["column"]), int(r["row"])) for r in ref
    ]
    links = []
    for item in rows(out / "set.csv"):
        e = item["layer"]
        im = cv.imread(str(cache / "micro" / f"trio-{e}.jpg"))
        for i, q in enumerate(triple):
            p = point(q)
            x = 56 + p.x - float(item["X"])
            y = 56 + float(item["Y"]) - p.y
            links.append([e, i + 1, *inspect(im, x, y, q[5], q[6])])
    cols = list(rows(out / "links.csv")[0])
    save(out / "history.csv", ["layer", "member"] + cols[2:], links)


if __name__ == "__main__":
    cv.setNumThreads(1)
    run(*map(Path, sys.argv[1:3]))
