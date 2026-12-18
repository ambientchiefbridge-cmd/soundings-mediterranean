"""Check Puglia tables and open bathymetry. Optionally recompute the full photo study."""

import argparse
import gzip
import hashlib
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from ..survey_tables import rows
from . import charts, plan, records, shelf, troughs
from .plan import data

photos = {
    "overview": 3,
    "reference": 5,
    "head": 10,
    "2019": 104,
    "2016": 104,
    "2022": 104,
    "focus": 12,
    "cluster": 30,
    "cliff": 57,
    "castro": 3,
}
counts = photos | {
    "alternate": 200,
    "checks": 355,
    "grid": 104,
    "levels": 78,
    "lexicon": 2400,
    "locator": 1,
    "neighbors": 441,
    "overlap": 314,
    "positions": 18,
    "rotunda": 18,
    "sonar": 23,
    "sources": 22,
    "sweeps": 118,
    "tests": 2931,
    "validation": 171,
}
bundled = ("shelf.nc", "cape.nc", "monopoli.nc", "vectors.zip")


def read(k, folder=data):
    return rows(folder / (k + ".csv"))


def unpack(folder):
    for name in bundled:
        b = (
            (data / name).read_bytes()
            if name.endswith(".zip")
            else gzip.decompress((data / (name + ".gz")).read_bytes())
        )
        h = next(p["sha256"] for p in read("sources") if p["file"] == name)
        assert hashlib.sha256(b).hexdigest() == h
        (folder / name).write_bytes(b)


def edge(p, r=30):
    return all(p[key] and float(p[key]) <= r for key in ["nearest_m", "opposite_m"])


def check():
    for k, n in counts.items():
        assert len(read(k)) == n, k
    assert {p["file"]: p["url"] for p in read("sources")} == plan.sources
    imgs = [p for k in photos for p in read(k)]
    assert len({p["file"] for p in imgs}) == 432
    for p in imgs:
        assert p["url"] == plan.url(
            *(int(p[k]) for k in ["year", "x", "y", "span", "pixels"])
        )
        assert len(p["sha256"]) == 64
    assert sum(int(r["atlas_gap"]) >= 100 for r in read("grid")) == 96
    assert sum(int(p["flag"]) for p in read("alternate")) == 10
    assert all(p["interior"] == "1" for p in read("levels"))
    for k in {r["pu"] for r in read("levels")}:
        d = [int(r["distance_m"]) for r in read("levels") if r["pu"] == k]
        assert len(d) == 6 and sorted(d) == d
    assert len([p for p in read("lexicon") if p["past"] == p["water"] == "1"]) == 8
    assert sum(int(p["curves"]) for p in read("sonar")) == 280
    for off, n, base, target in [(False, 19, 4, 17), (True, 152, 48, 61)]:
        c = [p for p in read("validation") if bool(int(p["shift"])) == off]
        assert (
            len(c),
            sum(int(r["median"]) >= 80 for r in c),
            sum(edge(r) for r in c),
        ) == (n, base, target)
    for names, n, choices, total in [
        ([p["id"] for p in read("grid")], 4320004, 274, 45),
        (["T" + str(i) for i in range(1, 13)], 3717083, 75, 71),
        (["Uluzzo", "Testa"], 358297, 6, 0),
    ]:
        ss = [r for r in read("sweeps") if r["id"] in names]
        assert sum(int(r["placements"]) for r in ss) == n
        assert sum(int(r["peaks"]) for r in ss) == choices
        assert sum(int(r["pass"]) for r in read("checks") if r["id"] in names) == total
    a = [p for p in read("overlap") if p["shift"] == "0" and p["score16"]]
    assert len(a) == 22 and [p["id"] for p in a if float(p["score16"]) >= 1] == ["I031"]
    with TemporaryDirectory() as name:
        folder = Path(name)
        unpack(folder)
        assert len(records.contours(folder)) == 280
    print("Puglia • 25 tables, 432 photo requests and four open survey files checked.")


def replay(folder, cache, download):
    if folder.resolve() == data.resolve() or (
        folder.exists() and any(folder.iterdir())
    ):
        raise ValueError("Use a new or empty output folder")
    folder.mkdir(parents=True, exist_ok=True)
    unpack(folder)
    if cache:
        for k in [*photos, "sources"]:
            for p in read(k):
                name = p["file"]
                if name in bundled:
                    continue
                dst = folder / name
                dst.parent.mkdir(exist_ok=True)
                shutil.copyfile(cache / name, dst)
    plan.ancillary(folder, download)
    if read("sources", folder) != read("sources"):
        raise ValueError("Source bytes differ from the release")
    plan.inputs(folder, download)
    plan.focus(folder, download)
    plan.cluster(folder, download)
    plan.compare(folder, download)
    plan.audit(folder, download)
    for name in photos:
        if read(name, folder) != read(name):
            raise ValueError("Photo export differs: " + name)
    shelf.distances(folder)
    shelf.neighbors(folder)
    shelf.controls(folder)
    shelf.castro(folder)
    shelf.sensitivity(folder)
    troughs.run(folder)
    records.notes(folder)
    records.survey(folder, records.match(folder))
    diff = [name for name in counts if read(name, folder) != read(name)]
    if diff:
        raise ValueError("Replay differs: " + str(diff))
    charts.plot(folder, folder)
    print("All 25 tables match after recomputation.")


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--out", type=Path)
    g = a.add_mutually_exclusive_group()
    g.add_argument("--cache", type=Path)
    g.add_argument("--download", action="store_true")
    x = a.parse_args()
    check()
    if x.out and (x.cache or x.download):
        replay(x.out, x.cache, x.download)
    elif x.out or x.cache or x.download:
        a.error("Use --out with --cache or --download.")


if __name__ == "__main__":
    main()
