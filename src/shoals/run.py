"""Check the published results or replay both screens in a separate directory."""

import argparse
import hashlib
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

from ..survey_tables import rows
from . import arcs, detail, pairs, plan
from .plan import root

data = root / "data/shoals"
figures = root / "figures/shoals"
manifests = {
    "images": 100,
    "alternate": 62,
    "soline": 7,
    "topo": 4,
    "spot": 14,
    "garbine": 7,
    "comparisons": 9,
    "older": 21,
    "charts": 2,
    "shores": 4,
}
tables = {
    "grid": 50,
    "areas": 50,
    "marks": 254,
    "reference": 7,
    "nearest": 510,
    "arcs": 1957,
    "arc_counts": 50,
    "arc": 21,
    "profiles": 119,
    "tongue": 7,
    "seams": 21,
    "moorings": 10,
    "other_arcs": 9,
    "history": 40,
    "wide_shifted": 8,
    "placements": 255,
    "shifted": 255,
    "arc_shifted": 1957,
}


def read(k, folder=data):
    return rows(folder / (k + ".csv"))


def filename(v):
    return v["id"] + "-" + v["series"] + ".jpg"


def check(out=None):
    for k, n in (manifests | tables | {"habitat": 22}).items():
        assert len(read(k)) == n, k
    images = {filename(v): v for k in manifests for v in read(k)}
    assert len(images) == sum(manifests.values())
    assert all(
        len(v["sha256"]) == 64 and v["url"].startswith("https://geoportal.dgu.hr/")
        for v in images.values()
    )
    for p in figures.glob("*.jpg"):
        verify(p, images[p.name])
    assert len(list(figures.glob("*.jpg"))) == 10
    assert {
        v["id"] + "-" + str(int(v["series"]) + 1) + ".jpg"
        for v in read("images")
        if float(v["nonwhite"]) < 0.78
    } == {filename(v) for v in read("alternate")}
    assert all(int(v["gap_m"]) >= 100 for v in read("grid"))
    assert [v["id"] for v in read("areas")] == [v["id"] for v in read("grid")]
    assert sum(int(v["both_water"]) for v in read("areas")) == 15341077
    assert all(int(v["higher"]) == 0 for v in read("reference"))
    marks = read("marks")
    assert all(
        int(q["product"]) == int(q["same_rim"]) * int(q["same_connector"])
        for q in marks
    )
    assert [q["id"] for q in marks if int(q["product"]) >= 75] == ["D28_01"]
    assert [q["area"] for q in read("arcs") if int(q["same"]) >= 22] == ["D07", "D46"]
    assert sum(int(q["same"]) >= 16 for q in read("arcs")) == 22
    assert all(
        float(q["circle_clearance_m"]) * (-1 if q["plan"] == "2011" else 1) > 0
        for q in read("moorings")
    )
    counts = read("placements")
    assert sum(int(q["centres"]) for q in counts if q["id"] != "Soline") == 7926292
    assert sum(int(q["centres"]) for q in read("arc_counts")) == 14664860
    assert (
        sum(int(q["matched"]) for q in read("shifted") if q["id"] != "Soline") == 1124
    )
    assert sum(int(q["matched"]) for q in read("arc_shifted")) == 42460
    wide = {q["id"]: q for q in read("wide_shifted")}
    assert wide["D28_01"]["matched"] == "828" and wide["D28_01"]["max"] == "11"
    assert wide["D07_03"]["max"] == "85" and wide["D07_03"]["best_row"] == "517"
    assert [
        q["usable_sections"]
        for q in read("history")
        if q["id"] == "D28_01" and q["series"] == "lidar"
    ] == ["0"]
    if out is not None:
        for k in tables:
            assert read(k, out) == read(k), k
        print("Reproduced", len(tables), "tables.")
    print("Summary checks passed.")
    return images


def verify(p, v):
    if hashlib.sha256(p.read_bytes()).hexdigest() != v["sha256"]:
        raise ValueError(f"Changed source {p.name}")


def raw(p, v, download):
    if not p.exists() and download:
        if (figures / p.name).is_file():
            shutil.copyfile(figures / p.name, p)
        else:
            r = requests.get(
                v["url"],
                timeout=120,
                headers={
                    "User-Agent": "Soundings/1.0 (+https://github.com/ambientchiefbridge-cmd/soundings-mediterranean)"
                },
            )
            r.raise_for_status()
            if (
                "method" not in v
                and hashlib.sha256(r.content).hexdigest() != v["sha256"]
            ):
                raise ValueError(f"Changed source {p.name}")
            p.write_bytes(r.content)
    if "method" not in v:
        verify(p, v)
    elif not p.is_file():
        raise FileNotFoundError(p)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["cache", "out", "field"]:
        parser.add_argument("--" + name, type=Path)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    images = check()
    if not any(vars(args).values()):
        return
    if (
        not args.cache
        or not args.out
        or args.out.resolve().is_relative_to(root.resolve())
    ):
        parser.error(
            "Supply --cache and --out. Use an output directory outside the project."
        )
    img = args.cache / "img"
    field = args.field or args.cache
    out = args.out
    for p in [img, field, out]:
        p.mkdir(parents=True, exist_ok=True)
    tile = field / "wc15.tif"
    raw(
        tile,
        next(
            v
            for v in read("water", data.parent / "prehistory")
            if v["name"] == tile.name
        ),
        args.download,
    )
    for v in read("observations", data.parent / "prehistory"):
        raw(field / (v["url"].split("habitat_mapping_")[1] + ".zip"), v, args.download)
    with ThreadPoolExecutor(3) as ex:
        list(
            ex.map(
                lambda item: raw(img / item[0], item[1], args.download), images.items()
            )
        )
    print("Checked", len(images), "DGU images and maps.")
    plan.select(tile, out)
    pairs.run(img, tile, out)
    pairs.field(field, out)
    pairs.history(img, tile, out)
    detail.run(img, out)
    arcs.run(img, tile, out)
    check(out)


if __name__ == "__main__":
    main()
