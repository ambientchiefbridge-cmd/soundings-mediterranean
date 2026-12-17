"""Check the release or replay the headland study into a separate directory."""

import argparse
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..shoals.run import raw, verify
from ..survey_tables import rows
from . import extra, habitat, patches, plan, screen
from .plan import data, root

tables = {
    "heads": 55,
    "counts": 1,
    "scores": 275,
    "extra": 420,
    "labels": 1248,
    "distances": 720,
    "proximity": 20,
}
static = {
    "queries": 30,
    "pool": 226,
    "video": 58,
    "images": 268,
    "sources": 8,
    "bioportal": 1,
}
figures = root / "figures/wake"


def read(k, out=data):
    return rows(out / (k + ".csv"))


def images():
    return {v["id"] + "-" + v["year"] + ".jpg": v for v in read("images")}


def check(out=None):
    for k, n in (tables | static).items():
        assert len(read(k)) == n, k
    if out is not None:
        for k in tables:
            assert read(k, out) == read(k), k
    img = images()
    assert len(img) == 268
    for k in ("M033", "M050", "M053"):
        p = figures / (k + "-2023.jpg")
        verify(p, img[p.name])
    heads = read("heads")
    assert sum(int(q["fresh"]) for q in heads) == 40
    s = read("scores")
    assert {
        (r["id"], role)
        for r in heads
        for role in ["neck", "cap", "back", "shallow", "deeper"]
    } == {(r["id"], r["role"]) for r in s}
    assert [
        sum(int(q[k]) for q in s)
        for k in ("trials", "eligible", "first_pass", "two_pass", "three_pass")
    ] == [457659, 334428, 1748, 141, 16]
    assert [
        (q["id"], q["role"], q["fresh"])
        for q in s
        if int(q["three_pass"]) and q["role"] in ("neck", "shallow", "deeper")
    ] == [("M050", "shallow", "0")]
    e = read("extra")
    assert sum(q["shift"] != "0" and int(q["usable"]) >= 13 for q in e) == 300
    assert {
        (q["id"], q["role"], q["shift"])
        for q in e
        if int(q["usable"]) >= 13 and int(q["common"]) >= 12
    } == {("M010", "back", "0"), ("M053", "cap", "0")}
    assert sum(int(q["samples"]) for q in read("video")) == 5457
    assert {q["id"] for q in read("video")} <= {q["id"] for q in read("pool")}
    points = [q for q in read("distances") if q["band"] == "-60" and q["sign"] == "-1"]
    assert (
        len(points) == 72
        and points[0]["fid"] == "4010"
        and points[0]["code"] == "G.3.5.1."
        and points[0]["distance"] == "0.196"
    )
    prox = [q for q in read("proximity") if q["sign"] == "-1" and q["set"] == "passed"]
    assert (
        sum(int(q["geometries"]) for q in prox) == 97
        and sum(int(q["within5"]) for q in prox) == 76
    )
    print("Checked 55 headlands, 3 bundled photo hashes and the 58-video review index.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["cache", "out"]:
        p.add_argument("--" + key, type=Path)
    p.add_argument("--download", action="store_true")
    a = p.parse_args()
    if not any(vars(a).values()):
        check()
        return
    if not (a.cache and a.out):
        p.error("Specify both --cache and --out")
    folder = a.cache / "img"
    for f in (a.cache, folder, a.out):
        if f.resolve().is_relative_to(root):
            p.error("Use directories outside the repository")
        f.mkdir(exist_ok=True, parents=True)
    for q in read("sources"):
        raw(a.cache / q["name"], q, a.download)

    def photo(item):
        k, v = item
        path = folder / k
        if not path.exists() and (figures / k).is_file():
            shutil.copyfile(figures / k, path)
        raw(path, v, a.download)

    with ThreadPoolExecutor(3) as pool:
        list(pool.map(photo, images().items()))
    patches.run(a.cache, a.out, a.download)
    plan.run(a.cache / "shore.json", a.out)
    screen.run(folder, a.cache / "depth.zip", a.out)
    extra.run(folder, a.out)
    habitat.run(a.cache, a.out)
    check(a.out)
    print("Matched all seven generated tables.")


if __name__ == "__main__":
    main()
