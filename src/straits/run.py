"""Check the release, or rebuild from original cached files."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import bearings
import cv2 as cv
import filament
import lookup
import pairs
import requests
import terrain
import thin
from selectors_coast import base, select

data = base / "data/straits"
earlier = base / "data/tides"
outputs = [
    "frames",
    "sources",
    "local",
    "ground",
    "elevation",
    "sea",
    "visibility",
    "thresholds",
    "rays",
    "crossings",
    "peak",
    "sensitivity",
    "filament",
    "registration",
    "section",
    "track",
    "candidates",
    "controls",
    "thin",
]


def rows(name, root=data):
    with (root / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify(out=None):
    assert len(rows("frames")) == 85
    assert sum(int(r["records"]) for r in rows("sources")) == 4402
    assert len(rows("screens")) == 170
    assert len({r["id"] for r in rows("screens") if float(r["nonwhite"]) == 0}) == 12
    assert len(rows("candidates")) == 209
    assert len(rows("controls")) == 171
    assert len(rows("thin")) == 925
    assert (
        max(
            (r for r in rows("candidates") if r["length_m"] == "44"),
            key=lambda r: float(r["joint_median"]),
        )["id"]
        == "N016_2"
    )
    assert len(rows("registration")) == 32
    assert [r["above5_of_65"] for r in rows("registration") if r["layer"] == "10"] == [
        "65",
        "65",
    ]
    assert [
        float(r["tower_gap"]) for r in rows("peak") if r["layer"] in ("97", "25")
    ] == [3.24, 3.27]
    assert [
        int(r["first_centre_clear_m"])
        for r in rows("thresholds")
        if r["anchor"] == "municipal"
        and r["foreground_added_m"] == "8"
        and r["rear_added_m"] in ("8", "0")
        and r["eye_asl_m"] == "2"
    ] == [789, 321]
    assert len(rows("rays")) == 1206 and len(rows("crossings")) == 341
    assert (
        len(rows("insets")) == 54
        and len(rows("cove")) == 15
        and len(rows("extra")) == 10
    )
    if out:
        for name in outputs:
            assert rows(name, out) == rows(name), name
        print(len(outputs), "tables reproduced.")
    print("Release checks passed.")


def store(r, dest, download, vector=False):
    dest.parent.mkdir(exist_ok=True, parents=True)
    if download and not dest.exists():
        res = requests.get(r["url"], timeout=120)
        res.raise_for_status()
        payload = res.content
    else:
        payload = dest.read_bytes()
    raw = (
        json.dumps(
            json.loads(payload)["features"], sort_keys=True, separators=(",", ":")
        ).encode()
        if vector
        else payload
    )
    assert hashlib.sha256(raw).hexdigest() == r["sha256"], dest
    if not dest.exists():
        dest.write_bytes(payload)


def rebuild(cache, old, out, download):
    cv.setNumThreads(1)
    assert out.resolve() != data.resolve()
    out.mkdir(parents=True, exist_ok=True)
    for f, folder in [
        ("screens", cache / "img"),
        ("extra", cache / "img"),
        ("insets", cache / "focus"),
        ("cove", cache / "focus"),
        ("screens", old / "sard"),
        ("offset", old / "sard"),
    ]:
        for r in rows(f, earlier if folder == old / "sard" else data):
            if r["sha256"]:
                store(r, folder / (r["id"] + "-" + r["layer"] + ".jpg"), download)
    for f in ["sources", "local"]:
        for r in rows(f):
            store(r, cache / (r["layer"] + ".json"), download, True)
    for r in rows("sources", earlier):
        if r["file"].endswith(".tif"):
            store(r, old / r["file"], download)
    for r in rows("elevation"):
        store(r, cache / r["file"], download)
    print("Source hashes passed.", flush=True)
    select(cache, out, old)
    lookup.run(cache, out)
    terrain.run(cache, out)
    filament.run(old / "sard", cache / "img", out)
    bearings.run(cache / "focus", out)
    pairs.run(old / "sard", earlier / "frames.csv", out / "controls.csv")
    pairs.run(cache / "img", out / "frames.csv", out / "candidates.csv")
    thin.run(old / "sard", cache / "img", out)
    verify(out)


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("--cache", type=Path)
    arg.add_argument("--old", type=Path)
    arg.add_argument("--out", type=Path)
    arg.add_argument("--download", action="store_true")
    a = arg.parse_args()
    if a.cache:
        if not a.out:
            arg.error("Specify --out with --cache")
        rebuild(a.cache, a.old or a.cache / "earlier", a.out, a.download)
    else:
        verify(a.out)
