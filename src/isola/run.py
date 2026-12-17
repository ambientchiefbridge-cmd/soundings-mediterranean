"""Verify the frozen northern Adriatic survey or run it in a separate directory."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..shoals.run import filename, raw, verify
from ..survey_tables import rows
from . import approach, detail, plan, screen
from .plan import root, source

manifests = {
    "photos": 76,
    "extra": 38,
    "controls": 12,
    "detail": 30,
    "follow": 24,
    "paths": 18,
    "topo": 8,
    "coastmap": 4,
}
results = {
    "regions": 4,
    "grid": 38,
    "areas": 38,
    "placements": 190,
    "marks": 214,
    "arcs": 2517,
    "old_marks": 214,
    "old_arcs": 2517,
    "arc_shifted": 2517,
    "shifted": 214,
    "wide": 7,
    "reference": 4,
    "control_profiles": 4,
    "ref_shifts": 4,
    "edges": 31,
    "path_baseline": 7,
}
ancillary = {"habitat": 8, "water": 2, "videos": 23, "queries": 40, "gallery": 14}
figures = root / "figures/isola"
bundled = [
    "Rina-2011",
    "I27_A013-lidar",
    "I31_A002-lidar",
    "I32_04-lidar",
    "I29_A066-2014-2016",
    "I35_01-lidar",
    "I30_01-2014-2016",
]


def read(name, directory=source):
    return rows(directory / (name + ".csv"))


def check(out=None):
    for name, n in (results | manifests | ancillary).items():
        assert len(read(name)) == n, name
    images = {filename(v): v for name in manifests for v in read(name)}
    assert len(images) == sum(manifests.values())
    assert all(
        len(v["sha256"]) == 64 and v["url"].startswith("https://geoportal.dgu.hr/")
        for v in images.values()
    )
    for name in bundled:
        p = figures / (name + ".jpg")
        verify(p, images[p.name])
    assert sum(int(q["tried"]) for q in read("regions")) == 6504
    assert sum(int(q["eligible"]) for q in read("regions")) == 290
    assert all(int(q["gap_m"]) >= 100 for q in read("grid"))
    assert {v["id"] for v in read("areas") if int(v["triple"]) == 0} == {
        "I05",
        "I06",
        "I07",
        "I08",
    }
    assert sum(int(q["triple"]) for q in read("areas")) == 9895842
    assert sum(int(q["centres"]) for q in read("placements")) == 5390814
    assert sum(int(q["arc_centres"]) for q in read("areas")) == 10016807
    for table, primary, old, two, older in [
        ("marks", "shifted", "old_marks", "two_product", "older_product"),
        ("arcs", "arc_shifted", "old_arcs", "two", "older"),
    ]:
        for shift, metric in [(primary, two), (old, older)]:
            for a, b in zip(read(table), read(shift), strict=True):
                assert a["id"] == b["id"] and a[metric] == b["observed"]
                assert int(b["matched"]) <= int(b["tried"]) == 96
    assert [v["id"] for v in read("marks") if int(v["three_path"]) >= 5] == [
        v["id"] for v in read("path_baseline")
    ]
    assert [v["id"] for v in read("marks") if int(v["two_product"]) >= 40] == [
        v["id"] for v in read("wide")
    ]
    assert max(int(v["three"]) for v in read("arcs")) == 18
    assert max(int(v["three_product"]) for v in read("marks")) == 44
    assert {v["id"]: v["older"] for v in read("reference")} == {
        "Soline": "0",
        "D28": "48",
        "D07": "19",
        "D46": "17",
    }
    assert sum(int(v["matched"]) for v in read("path_baseline")) == 13269
    if out:
        for name in results:
            assert read(name, out) == read(name), name
        print("Reproduced", len(results), "tables.")
    print("Northern Adriatic consistency checks passed.")
    return images


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ["cache", "out", "field"]:
        parser.add_argument("--" + k, type=Path)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    images = check()
    if not any(vars(args).values()):
        return
    if (
        not args.out
        or not args.cache
        or any(
            p.resolve().is_relative_to(root.resolve()) for p in [args.out, args.cache]
        )
    ):
        parser.error("Supply --cache and --out outside the checkout.")
    cache = args.cache
    out = args.out
    field = args.field or cache
    img = cache / "img"
    for p in (out, field, img):
        p.mkdir(exist_ok=True, parents=True)
    for q in read("water"):
        raw(cache / q["name"], q, args.download)
    wc = next(
        q for q in read("water", root / "data/prehistory") if q["name"] == "wc15.tif"
    )
    raw(field / wc["name"], wc, args.download)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda p: raw(img / p, images[p], args.download), images))
    print("Checked", len(images), "DGU responses and 3 WorldCover files.")
    tile = plan.mosaic(cache)
    plan.select(tile, out)
    screen.run(img, tile, out)
    detail.run(img, field / wc["name"], out)
    approach.run(img, tile, out)
    check(out)


if __name__ == "__main__":
    main()
