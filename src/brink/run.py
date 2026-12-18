"""Check published tables by default. Recompute from source photographs on request."""

import argparse
import shutil
from collections import Counter
from pathlib import Path

from ..survey_tables import rows
from . import controls, plan, register, repeat, rooms
from .plan import data, root

manifests = {
    "index": 2,
    "survey": 63,
    "1963": 63,
    "2019": 63,
    "cut": 4,
    "axis": 4,
    "detail": 10,
    "context": 5,
    "link": 1,
    "ncs": 3,
}
tables = {
    "grid": 90,
    "counts": 63,
    "marks": 630,
    "repeat": 630,
    "controls": 5670,
    "exposure": 6,
    "best": 474,
    "fits": 2,
    "gaps": 630,
    "bounds": 4,
    "inset": 10,
    "inset_counts": 1,
    "inset_repeat": 10,
    "print": 135,
    "axis_check": 100,
}
fig = root / "figures/brink"


def read(k, folder=data):
    return rows(folder / (k + ".csv"))


def check():
    for k, n in (manifests | tables).items():
        assert len(read(k)) == n, k
    images = [p for name in manifests for p in read(name)]
    assert len({p["file"] for p in images}) == 218
    for p in images:
        assert p["url"] == plan.url(
            *(int(p[k]) for k in ["year", "x", "y", "span", "pixels"])
        )
        assert len(p["sha256"]) == 64
    ids = [p["id"] for p in read("grid") if int(p["fresh"])]
    assert len(ids) == 63 and all(
        int(p["fresh"]) == (min(int(p["atlas_gap"]), int(p["pilot_gap"])) >= 100)
        for p in read("grid")
    )
    for name, suffix in [("survey", ""), ("1963", "-1963"), ("2019", "-2019")]:
        assert [p["file"] for p in read(name)] == [f"img/{k}{suffix}.jpg" for k in ids]
    assert [p["id"] for p in read("counts")] == ids
    assert [
        sum(int(p[k]) for p in read("counts"))
        for k in ["segments", "proposals", "sea", "land"]
    ] == [123928, 596830, 107144, 94218]

    def key(r):
        return r["id"], r["zone"], r["rank"]

    order = [key(p) for p in read("marks")]
    assert order == [key(p) for p in read("repeat")] == [key(p) for p in read("gaps")]
    assert order == [
        (k, z, str(i)) for k in ids for z in ["sea", "land"] for i in range(1, 6)
    ]
    c = read("controls")
    for i, p in enumerate(read("repeat")):
        a = c[i * 9 : i * 9 + 9]
        assert [(key(v), int(v["shift"])) for v in a] == [(key(p), j) for j in range(9)]
        assert p["covered"] == a[0]["usable"]
        ok = [q for q in a[1:] if int(q["usable"])]
        assert len(ok) == int(p["n"])
        for year in ("1963", "2019"):
            assert int(p["ge" + year]) == sum(
                float(v["c" + year]) >= float(p["c" + year]) for v in ok
            )
    eligible = {
        key(p) for p in read("repeat") if int(p["n"]) >= 4 and int(p["covered"])
    }
    assert eligible == {key(p) for p in read("best")}
    assert Counter(p["zone"] for p in read("best")) == {"sea": 202, "land": 272}
    wins = {key(p) for p in read("best") if p["winner"] == "0"}
    assert wins == {
        key(p)
        for p in read("repeat")
        if key(p) in eligible and p["ge1963"] == p["ge2019"] == "0"
    }
    assert Counter(z for k, z, i in wins) == {"sea": 14, "land": 33}
    assert Counter(p["zone"] for p in read("best") if int(p["winner"]) > 0) == {
        "sea": 29,
        "land": 21,
    }
    assert all(int(p["inside_top5"]) == 0 for p in read("exposure"))
    assert min(float(p["gap_m"]) for p in read("gaps")) == 16.8
    for t in ("95", "120", "150"):
        for i, n, h in [(True, 5, 2), (False, 23, 15)]:
            a = [
                p
                for p in read("print")
                if p["threshold"] == t and (p["shift"] == "0") == i and p["wet"] == "1"
            ]
            assert len(a) == n and sum(int(p["within5"]) > 0 for p in a) == h
    print("Checked 63 primary cells and one targeted inset against the frozen tables.")


def replay(folder, cache, download):
    if folder.resolve() == data.resolve() or (
        folder.exists() and any(folder.iterdir())
    ):
        raise ValueError("Choose a new or empty output directory")
    folder.mkdir(exist_ok=True, parents=True)
    if cache:
        for k in [p["file"] for name in manifests for p in read(name)] + ["Nissia.pdf"]:
            dst = folder / k
            dst.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(cache / k, dst)
    plan.prepare(folder, download)
    for name in manifests:
        if name in ("index", "survey"):
            continue
        jobs = [
            (p["file"], *[int(p[k]) for k in ("year", "x", "y", "span", "pixels")])
            for p in read(name)
        ]
        plan.acquire(folder, jobs, name, download)
    for name in manifests:
        if read(name) != read(name, folder):
            raise ValueError("Upstream or cache differs: " + name)
    rooms.search(folder)
    repeat.compare(folder)
    controls.exposure(folder)
    controls.winners(folder)
    register.registration(folder, download)
    controls.axis(folder)
    diff = [k for k in manifests | tables if read(k) != read(k, folder)]
    if diff:
        raise ValueError("Replay differs: " + str(diff))
    print(f"Matched all {len(manifests | tables)} tables including source manifests.")


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--out", type=Path)
    group = a.add_mutually_exclusive_group()
    group.add_argument("--cache", type=Path)
    group.add_argument("--download", action="store_true")
    x = a.parse_args()
    check()
    if x.out and (x.cache or x.download):
        replay(x.out, x.cache, x.download)
    elif x.out or x.cache or x.download:
        a.error("Use --out with --cache or --download.")


if __name__ == "__main__":
    main()
