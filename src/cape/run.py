"""Check the Cape release or rebuild its tables outside the repository."""

import argparse
import hashlib
import json
from pathlib import Path

import confirm
import cv2 as cv
import ground
import lagoon
import network
import reach
import register
import requests
import rings

from strip import base, choose, rows

data = base / "data/cape"
manifests = {
    "images": "img",
    "reserve": "img",
    "earlier": "img",
    "parker": "img",
    "lagoon": "img",
    "towers": "land",
    "micro": "micro",
    "set": "micro",
}
tables = [
    "frames",
    "north",
    "rings",
    "screen",
    "checks",
    "groups",
    "members",
    "shore",
    "rounding",
    "mounds",
    "retest",
    "links",
    "history",
    "reference",
    "registration",
    "reach",
]


def check(out=None):
    def r(name):
        return rows(data / (name + ".csv"))

    assert sum(len(r(name)) for name in manifests) == 438
    assert len(r("frames")) == 42 and len(r("north")) == 13
    assert not any(q["overlap"] for q in r("frames") + r("north"))
    assert len(r("lidar")) == 23 and len(r("sources")) + len(r("southern")) == 10
    assert sum(int(q["n_centres"]) for q in r("screen")[1:]) == 19046026
    assert [q["id"] for q in r("rings")] == [q["id"] for q in r("checks")]
    marks = [q for q in r("checks") if q["id"][0] != "P"]
    assert (
        len(marks) == 550 and max(marks, key=lambda q: int(q["both"]))["id"] == "C34_1"
    )
    assert sum(int(q["triples"]) for q in r("groups")[1:]) == 2731
    assert max(int(q["weakest_of_six"] or 0) for q in r("groups")) == 24
    assert len(r("reach")) == 138 and sum(int(q["all_40_60"]) for q in r("reach")) == 12
    assert (
        r("shore")[0]["shore_m"] == "1211.19"
        and r("rounding")[0]["shore_m"] == "214.11"
    )
    assert (
        len(r("history")) == 45 and len(r("links")) == 60 and len(r("reference")) == 30
    )
    assert [
        q["layer"]
        for q in r("registration")
        if q["usable"] == "1" and min(int(q[k]) for k in "abc") > 36
    ] == ["06", "10"]
    assert [q["tower_gap"] for q in r("retest")[:2]] == ["3.24", "3.27"]
    if out is not None:
        for name in tables:
            assert rows(out / (name + ".csv")) == r(name), name
        print(len(tables), "tables reproduced.")
    print("Release checks passed.")


def fetch(row, p, download, vector=False):
    if download and not p.exists():
        req = requests.get(row["url"], timeout=120)
        req.raise_for_status()
        payload = req.content
    else:
        payload = p.read_bytes()
    raw = (
        json.dumps(
            json.loads(payload)["features"], sort_keys=True, separators=(",", ":")
        ).encode()
        if vector
        else payload
    )
    if hashlib.sha256(raw).hexdigest() != row["sha256"]:
        raise ValueError(f"Source changed: {p}")
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(payload)


def build(cache, out, tile, download):
    if out.resolve() == data.resolve():
        raise ValueError("Use a separate output folder")
    out.mkdir(parents=True, exist_ok=True)
    cv.setNumThreads(1)
    for name, folder in manifests.items():
        for r in rows(data / (name + ".csv")):
            fetch(r, cache / folder / (r["id"] + "-" + r["layer"] + ".jpg"), download)
    for name in ("sources", "southern"):
        for r in rows(data / (name + ".csv")):
            fetch(
                r,
                cache / "ground" / (r["zone"] + "-" + r["layer"] + ".json"),
                download,
                True,
            )
    for r in rows(data / "lidar.csv"):
        fetch(r, cache / "ground" / (r["tile"] + "-" + r["kind"] + ".zip"), download)
    wc = next(
        r for r in rows(base / "data/tides/sources.csv") if r["file"] == "N39E009.tif"
    )
    fetch(wc, tile, download)
    print("All input hashes matched.", flush=True)
    for name in manifests:
        (out / (name + ".csv")).write_bytes((data / (name + ".csv")).read_bytes())
    (out / "lidar.csv").write_bytes((data / "lidar.csv").read_bytes())
    choose(tile, out)
    lagoon.plan(tile, out)
    for step in [rings, confirm, ground, network, reach, register]:
        step.run(cache, out)
    check(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--tile", type=Path)
    parser.add_argument("--download", action="store_true")
    opt = parser.parse_args()
    if opt.cache:
        if not opt.out:
            parser.error("--cache requires --out")
        build(opt.cache, opt.out, opt.tile or opt.cache / "N39E009.tif", opt.download)
    else:
        check(opt.out)
