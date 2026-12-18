"""Verify the public experiment, or reproduce every table in a fresh folder."""

import argparse
import gzip
import hashlib
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import requests

from ..survey_tables import rows
from . import charts, nearby, openings, plan, pool, sea
from .plan import data

counts = {
    "sources": 13,
    "national": 129,
    "pianosa": 4,
    "pool": 45,
    "thresholds": 3,
    "coarse": 3,
    "connections": 39,
    "separation": 6,
    "marks": 215,
    "known": 1341,
    "nearby": 1935,
    "counts": 43,
    "controls": 1935,
    "extent": 43,
}


def read(name, folder=data):
    return rows(folder / (name + ".csv"))


def unpack(folder):
    name = "gargano.nc"
    raw = gzip.decompress((data / (name + ".gz")).read_bytes())
    sha = next(r["sha256"] for r in read("sources") if r["file"] == name)
    assert hashlib.sha256(raw).hexdigest() == sha
    (folder / name).write_bytes(raw)


def rank(group):
    valid = {
        int(p["shift"]): min(float(p["p2000"]), float(p["p2006"]))
        for p in group
        if int(p["usable"])
    }
    eligible = 0 in valid and len(valid) >= 5
    return eligible, eligible and valid[0] > 0 and all(
        v < valid[0] for k, v in valid.items() if k
    )


def check():
    for k, n in counts.items():
        assert len(read(k)) == n, k
    assert {p["file"]: p["url"] for p in read("sources")} == plan.sources
    images = read("national") + read("pianosa")
    assert len({r["sha256"] for r in images}) == 133
    for p in images:
        assert p["url"] == plan.national(
            *(int(p[k]) for k in ("year", "x", "y", "span", "pixels"))
        )
    assert min(int(p["atlas_gap_m"]) for p in read("extent")) == 4121
    assert sum(int(p["tests"]) for p in read("counts")) == 775269
    for offset, total, edge in [(False, 149, 133), (True, 1192, 645)]:
        a = [p for p in read("known") if bool(int(p["shift"])) == offset]
        assert (len(a), sum(int(p["edge"]) for p in a)) == (total, edge)
    controls = read("controls")
    marks = read("marks")
    for m in marks:
        group = [
            r for r in controls if (r["grid"], r["rank"]) == (m["grid"], m["rank"])
        ]
        assert sorted(int(r["shift"]) for r in group) == list(range(9))
        assert rank(group) == (int(m["eligible"]), int(m["winner"]))
    assert sum(int(r["eligible"]) for r in marks) == 157
    assert sum(int(r["winner"]) for r in marks) == 93
    for offset, total, near, blue in [(False, 93, 9, 4), (True, 596, 36, 16)]:
        a = [
            p
            for p in read("nearby")
            if bool(int(p["shift"])) == offset and int(p["winner"]) and int(p["usable"])
        ]
        assert (
            len(a),
            sum(float(r["gap_m"]) <= 30 for r in a),
            sum(int(r["hits"]) >= 2 for r in a),
        ) == (total, near, blue)
    assert {r["tests"] for r in read("pool")} == {"10123"}
    assert [
        rank([r for r in read("pool") if int(r["rank"]) == i]) for i in range(1, 6)
    ] == [(1, 1), (0, 0), (1, 0), (1, 0), (1, 1)]
    assert (
        next(
            r["separation_m"]
            for r in read("separation")
            if r["pu"] == "1624" and r["other"] == "1722"
        )
        == "3013.1"
    )
    with TemporaryDirectory() as name:
        path = Path(name)
        unpack(path)
        sea.run(path)
        for k in ("thresholds", "connections"):
            assert read(k, path) == read(k), k
    print(
        "14 tables checked. Recomputed the three shelf connections from the open grid."
    )


def fetch(url, sha):
    for attempt in range(3):
        try:
            res = requests.get(
                url, timeout=120, headers={"Accept-Encoding": "identity"}
            )
            res.raise_for_status()
            if hashlib.sha256(res.content).hexdigest() != sha:
                raise ValueError("Snapshot changed for " + url)
            return res.content
        except requests.RequestException:
            if attempt == 2:
                raise


def replay(folder, cache, download):
    if folder.resolve() == data.resolve() or (
        folder.exists() and any(folder.iterdir())
    ):
        raise ValueError("Use a new or empty output folder")
    folder.mkdir(exist_ok=True, parents=True)
    unpack(folder)
    for table in ("sources", "national", "pianosa"):
        for r in read(table):
            k = r["file"]
            if k == "gargano.nc":
                continue
            if cache:
                shutil.copyfile(cache / k, folder / k)
            elif table == "sources":
                (folder / k).write_bytes(fetch(r["url"], r["sha256"]))
    plan.documents(folder)
    if read("sources", folder) != read("sources"):
        raise ValueError("Source files differ")
    pts = plan.frames(folder, download)
    plan.island(folder, download)
    for table in ("national", "pianosa"):
        if read(table, folder) != read(table):
            raise ValueError("Photo export differs for " + table)
    sea.run(folder)
    sea.compare(folder)
    openings.main(folder, pts)
    nearby.run(folder)
    pool.run(folder)
    changes = [name for name in counts if read(name, folder) != read(name)]
    if changes:
        raise ValueError("Replay differs for " + str(changes))
    charts.plot(folder, folder)
    print("All 14 tables match after recomputation.")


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
