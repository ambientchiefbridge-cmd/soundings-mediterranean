"""Audit the released diagnostics or rerun in a clean directory."""

import argparse
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import shapely as sh

from ..shoals.run import raw, verify
from ..survey_tables import rows
from . import context, diagnose, edges, plan, repeat, rescan
from .plan import data, root

tables = {
    "heads": 194,
    "counts": 3,
    "centres": 249,
    "tested": 996,
    "edges": 6984,
    "failure": 11,
    "sensitivity": 144,
    "ablation": 20,
    "repeat": 3057,
    "bottom": 1022,
    "dense": 69,
    "dense_counts": 138,
    "dense_lines": 1322,
}
manifests = {"images": 686, "sources": 10, "references": 11}
figs = root / "figures/sill"
samples = ("M033", "M040", "Morell", "A025", "A073", "B018", "B040", "C039")


def read(k, out=data):
    return rows(out / (k + ".csv"))


def photos():
    return {q["id"] + "-" + q["year"] + ".jpg": q for q in read("images")}


def bundled(k):
    return (root / "figures/wake" if k == "M033-2023.jpg" else figs) / k


def check(out=None):
    for k, n in (tables | manifests).items():
        assert len(read(k)) == n, k
    if out is not None:
        for k in tables:
            assert read(k) == read(k, out), k
    images = photos()
    assert len(images) == 686
    for k in samples:
        name = k + "-2023.jpg"
        verify(bundled(name), images[name])
    fresh = {r["id"]: r for r in read("heads") if not r["control"]}
    assert len(fresh) == 192 and min(int(q["gap"]) for q in fresh.values()) >= 100
    footprints = [
        sh.box(x - 200, y - 200, x + 200, y + 200)
        for x, y in [(int(q["X"]), int(q["Y"])) for q in fresh.values()]
    ]
    assert sh.union_all(footprints).area == 28415158
    assert (
        sum(
            q["blank"] == "1" and q["id"] in fresh and fresh[q["id"]]["reversed"] == "1"
            for q in read("centres")
        )
        == 44
    )
    assert sum(int(q["kept"]) for q in read("tested")) == len(read("edges"))
    assert {
        r["id"]
        for r in read("sensitivity")
        if r["method"] == "revised"
        and r["metres"] == "4"
        and r["limit"] == "5"
        and r["hit"] == "1"
    } == {"M033", "M040", "Morell", "Morell-museum", "A025-museum"}
    b = [
        r
        for r in read("repeat")
        if r["id"].startswith("B")
        and r["mode"] == "sea"
        and r["role"] == "head"
        and r["eligible"] == "1"
    ]
    for shifted, alln, hits in [(False, 134, 39), (True, 110, 10)]:
        z = [r for r in b if (r["shift"] != "0") == shifted]
        assert len(z) == alln and sum(int(q["minimum"]) >= 12 for q in z) == hits
    assert {
        q["id"] for q in read("dense_lines") if q["role"] == "head" and q["rank"] == "1"
    } >= {"D030", "M033", "M040"}
    assert sum(int(q["n"]) for q in read("bottom")) == 6321
    print("Checked 249 squares, 8 bundled photo hashes and 13 numerical tables.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ("cache", "out"):
        parser.add_argument("--" + k, type=Path)
    parser.add_argument("--download", action="store_true")
    a = parser.parse_args()
    if not any(vars(a).values()):
        check()
        return
    if not (a.cache and a.out):
        parser.error("Supply both --cache and --out")
    for d in [a.cache, a.cache / "img", a.out]:
        if d.resolve().is_relative_to(root):
            parser.error("Use directories outside the repository")
        d.mkdir(exist_ok=True, parents=True)
    for q in read("sources"):
        raw(a.cache / q["name"], q, a.download)

    def get(item):
        k, q = item
        f = a.cache / "img" / k
        if not f.exists() and bundled(k).exists():
            shutil.copyfile(bundled(k), f)
        raw(f, q, a.download)

    with ThreadPoolExecutor(3) as ex:
        list(ex.map(get, photos().items()))
    plan.run(a.cache, a.out)
    edges.run(a.cache, a.out)
    diagnose.run(a.cache, a.out)
    context.tests(a.cache, a.out)
    repeat.run(a.cache, a.out)
    context.substrate(a.cache, a.out)
    rescan.run(a.cache, a.out)
    check(a.out)
    print("All thirteen recomputed tables match.")


if __name__ == "__main__":
    main()
