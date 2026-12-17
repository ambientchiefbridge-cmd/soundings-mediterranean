"""Check the coastal crossing tables or recompute in a separate directory."""

import argparse
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..shoals.run import filename, raw, verify
from ..survey_tables import rows
from . import context, fixed, longer, plan, testbed
from .plan import data, root

figures = root / "figures/spans"
counts = {
    "channels": 375,
    "routes": 117,
    "scores": 1170,
    "fixed": 30,
    "longer": 585,
    "repeat": 11,
    "observations": 266,
}
static = {"images": 351, "context": 170, "habitat": 19, "registry": 133, "sections": 33}


def read(k, out=data):
    return rows(out / (k + ".csv"))


def sources():
    return {filename(v): v for k in ["images", "context"] for v in read(k)}


def check(out=None):
    for k, n in (counts | static).items():
        assert len(read(k)) == n, k
    if out is not None:
        for k in counts:
            assert read(k, out) == read(k), k
    img = sources()
    assert len(img) == 521
    assert all(
        v["url"].startswith("https://geoportal.dgu.hr/") and len(v["sha256"]) == 64
        for v in img.values()
    )
    photos = list(figures.glob("*.jpg"))
    assert len(photos) == 16
    for p in photos:
        verify(p, img[p.name])
    assert sum(int(v["clearance"]) >= 100 for v in read("channels")) == 113
    scores = read("scores")
    assert {
        (r["id"], b, str(s))
        for r in read("routes")
        for b in map(str, testbed.bands)
        for s in [1, -1]
    } == {(r["id"], r["band"], r["sign"]) for r in scores}
    central = [q for q in scores if q["id"].startswith("J") and q["band"] == "0"]
    assert sum(int(q["trials"]) for q in central) == 3959676
    assert sum(int(q["joint_pass"]) for q in central) == 47
    assert {q["id"] for q in central if int(q["joint_pass"])} == {"J070", "J080"}
    assert {v["id"] for v in read("repeat") if int(v["passes"]) >= 3} == {
        "J009",
        "J082",
        "Pasman",
        "Babuljas",
    }
    assert sum(int(v["pass"]) for v in read("repeat")) == 0
    for m in ["blue-green", "red cutoff"]:
        assert [
            (q["id"], q["band"], q["sign"])
            for q in read("fixed")
            if q["id"].startswith("J")
            and q["extra_mask"] == m
            and int(q["support"]) >= 13
        ] == [("J041", "-60", "-1")]
    assert all(int(q["pass"]) == 0 for q in read("fixed"))
    print(
        "Crossings checked. 113 search routes, 4 reference axes, 521 DGU manifest entries, 16 bundled image hashes."
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["out", "cache", "field", "north"]:
        p.add_argument("--" + key, type=Path)
    p.add_argument("--download", action="store_true")
    a = p.parse_args()
    if not any(vars(a).values()):
        check()
        return
    if not a.out or not a.cache:
        p.error("Specify both --cache and --out")
    field, north = a.field or a.cache, a.north or a.cache
    img = a.cache / "img"
    for d in [a.out, a.cache, img, field, north]:
        if d.resolve().is_relative_to(root):
            p.error("Use directories outside the repository")
        d.mkdir(parents=True, exist_ok=True)
    water = rows(root / "data/prehistory/water.csv") + [
        v for v in rows(root / "data/isola/water.csv") if v["name"] == "n45.tif"
    ]
    paths = []
    for v in water:
        path = (north if v["name"] == "n45.tif" else field) / v["name"]
        raw(path, v, a.download)
        paths.append(path)

    def get(item):
        name, v = item
        f = img / name
        if not f.exists() and (figures / name).is_file():
            shutil.copyfile(figures / name, f)
        raw(f, v, a.download)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(get, sources().items()))
    plan.run(paths, a.out)
    plan.choose(a.out)
    testbed.run(img, a.out)
    fixed.run(img, a.out)
    longer.run(img, a.out)
    longer.repeat(img, a.out)
    context.run(field, a.out, a.download)
    check(a.out)
    print("Reproduced all seven numerical tables.")


if __name__ == "__main__":
    main()
