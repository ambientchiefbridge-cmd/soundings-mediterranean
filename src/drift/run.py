"""Offline checks and a separate-output replay of the southern Adriatic search."""

import argparse
import math
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from shapely.geometry import LineString, Polygon

from ..shoals.run import filename, raw, verify
from ..survey_tables import rows
from . import detail, offshore, plan, screen
from .plan import root, source

manifests = {
    "photos": 168,
    "controls": 6,
    "pasman": 3,
    "close": 46,
    "topo": 8,
    "maps": 5,
}
results = {
    "regions": 4,
    "grid": 56,
    "placements": 3712,
    "segments": 805,
    "area": 116,
    "shoal_counts": 912,
    "shoals": 151,
    "detail": 23,
    "sensitivity": 69,
}
ancillary = {"habitat": 49, "videos": 18, "pool": 268, "registry": 27, "queries": 30}
figures = root / "figures/drift"
bundled = [
    "Pasman-2024",
    "F24_b02-lidar",
    "F24_r01-2017",
    "F24_r02-lidar",
    "F24-2014-2016",
    "F47_r01-lidar",
    "F47-2011",
    "F22_b01-lidar",
    "F12_n01-lidar",
    "F20_b04-lidar",
    "F46_b02-lidar",
]


def read(name, directory=source):
    return rows(directory / (name + ".csv"))


def total(records, key):
    return sum(int(q[key]) for q in records)


def distance_to_proposal(q):
    """Rasovatica, fish/shellfish proposal, table 2-1, HTRS96/TM."""
    site = Polygon(
        [
            (552152.77, 4775472.18),
            (552277.09, 4775520.40),
            (552365.39, 4775292.73),
            (552241.02, 4775244.49),
        ]
    )
    x, y = float(q["X"]), float(q["Y"])
    a = math.radians(float(q["angle"]))
    line = LineString([(x, y), (x + 30 * math.cos(a), y - 30 * math.sin(a))])
    return site.distance(line)


def check(out=None):
    for name, n in (results | manifests | ancillary).items():
        assert len(read(name)) == n, name
    images = {filename(v): v for name in manifests for v in read(name)}
    assert len(images) == sum(manifests.values())
    assert all(
        len(v["sha256"]) == 64 and v["url"].startswith("https://geoportal.dgu.hr/")
        for v in images.values()
    )
    for k in bundled:
        verify(figures / (k + ".jpg"), images[k + ".jpg"])
    verify(figures.parent / "shoals/Soline-2023.jpg", images["Soline-2023.jpg"])
    assert (
        total(read("regions"), "tried") == 5652
        and total(read("regions"), "eligible") == 247
    )
    assert all(int(q["gap_m"]) >= 100 for q in read("grid"))
    areas = [
        q for q in read("area") if q["style"] == "broad" and q["area"].startswith("F")
    ]
    assert {q["area"] for q in areas if not int(q["joint"])} == {"F38", "F40"}
    assert total(areas, "joint") == 4466384
    pool = {q["id"]: q for q in read("pool")}
    assert len(pool) == 268 and total(pool.values(), "earlier") == 52
    assert {q["id"] for q in read("videos")} <= pool.keys()
    seen = {k for k, v in pool.items() if int(v["earlier"])}
    for i, q in enumerate(read("queries"), 1):
        current = {k for k, v in pool.items() if str(i) in v["query_rows"].split()}
        assert len(current) == int(q["distinct"])
        assert sum(pool[k]["earlier"] == "0" for k in current) == int(
            q["outside_previous"]
        )
        assert len(current - seen) == int(q["not_seen_yet"])
        seen.update(current)
    assert len(seen) == 268 and total(read("queries"), "not_seen_yet") == 216
    finalists = {q["id"]: q for q in read("detail")}
    assert len(finalists) == 23
    coverage = {q["id"]: q for q in read("registry")}
    assert set(coverage) == set(finalists) | {
        "D28_b01",
        "Soline_b01",
        "Pasman_r01",
        "Nozdra",
    }
    assert all(q["features"] == "513" for q in coverage.values())
    assert {k: v["overlap_ids"] for k, v in coverage.items() if int(v["overlaps"])} == {
        "Soline_b01": "P-6256",
        "Pasman_r01": "Z-27 Z-74",
    }
    counts = []
    for style in ("narrow", "broad", "outer"):
        distant = style == "outer"
        trials = [
            q
            for q in read("shoal_counts" if distant else "placements")
            if q["area"].startswith("F") and q.get("style", "outer") == style
        ]
        hits = [
            q
            for q in read("shoals" if distant else "segments")
            if q["id"].startswith("F") and q.get("style", "outer") == style
        ]
        passing = [q for q in hits if int(q["common"]) >= (7 if distant else 5)]
        controls = [finalists[q["id"]] for q in passing]
        assert all(
            q["common"] == r["original"] for q, r in zip(passing, controls, strict=True)
        )
        counts.append(
            (
                total(trials, "centres" if distant else "starts"),
                len(hits),
                len(passing),
                total(hits, "matched"),
                total(controls, "matched"),
                sum(int(q["common"]) >= int(q["required"]) for q in controls),
            )
        )
    assert counts == [
        (5620000, 349, 5, 75760, 39, 4),
        (9030784, 416, 15, 95425, 268, 10),
        (13236352, 141, 3, 169913, 286, 1),
    ]
    for r in read("sensitivity"):
        q = finalists[r["id"]]
        assert q["matched"] == r["controls"]
        if r["threshold"] == "2":
            assert int(r["central_pass"]) == int(int(q["common"]) >= int(q["required"]))
            assert q["pass"] == r["controls_central_pass"]
    gap = distance_to_proposal(
        next(q for q in read("segments") if q["id"] == "F20_b04")
    )
    print(f"Rasovatica proposal to strip, {gap:.1f} m.")
    if out:
        for name in results:
            assert read(name, out) == read(name), name
        print("Reproduced", len(results), "tables.")
    print("Southern Adriatic consistency checks passed.")
    return images


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ["cache", "out", "field"]:
        p.add_argument("--" + k, type=Path)
    p.add_argument("--download", action="store_true")
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    images = check()
    if not any(vars(args).values()):
        return
    cache, out = args.cache, args.out
    field = args.field or cache
    if (
        not cache
        or not out
        or any(x.resolve().is_relative_to(root.resolve()) for x in [cache, out, field])
    ):
        p.error(
            "Use --cache and --out outside the checkout, also for the optional --field."
        )
    img = cache / "img"
    for path in (img, out, field):
        path.mkdir(parents=True, exist_ok=True)
    wc = next(
        q for q in read("water", root / "data/prehistory") if q["name"] == "wc15.tif"
    )
    tile = field / wc["name"]
    raw(tile, wc, args.download)

    def get(k):
        if args.download and not (img / k).exists() and (figures / k).is_file():
            shutil.copyfile(figures / k, img / k)
        raw(img / k, images[k], args.download)

    with ThreadPoolExecutor(3) as pool:
        list(pool.map(get, images))
    print("Checked", len(images), "DGU responses and the WorldCover tile.", flush=True)
    plan.select(tile, out)
    screen.run(img, tile, out)
    offshore.run(img, tile, out)
    detail.run(img, tile, out)
    check(out)


if __name__ == "__main__":
    main()
