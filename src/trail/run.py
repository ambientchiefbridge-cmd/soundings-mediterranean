"""Verify the released observations or reproduce the numerical analysis."""

import argparse
import hashlib
import json
from pathlib import Path

import cv2 as cv
import inner
import plan
import requests
import rocks
import scan
import sketch
import sky
import span
import tip
from lag import base

from strip import rows

data = base / "data/trail"
tables = [
    "frames",
    "screen",
    "checks",
    "dimmer",
    "tip",
    "skyline",
    "curves",
    "viewpoints",
    "span",
    "joint",
    "sketch",
    "row",
    "inner",
    "area",
    "around",
]


def records(name):
    return rows(data / (name + ".csv"))


def check(out=None):
    assert [
        len(records(k)) for k in ["images", "wide", "history", "sources", "videos"]
    ] == [185, 4, 30, 6, 27]
    assert [len(records(k)) for k in tables] == [
        37,
        37,
        616,
        585,
        14,
        28,
        504,
        1136,
        1136,
        1136,
        20,
        3,
        7,
        1,
        36,
    ]
    assert len({r["url"] for r in records("videos")}) == 27
    frames = records("frames")
    assert [q["id"] for q in frames] == [q["id"] for q in records("screen")]
    for p in ("cape/frames", "cape/north", "tides/frames", "straits/frames"):
        prior = rows(base / ("data/" + p + ".csv"))
        assert all(
            abs(int(q["X"]) - int(r["X"])) >= 400
            or abs(int(q["Y"]) - int(r["Y"])) >= 400
            for q in frames
            for r in prior
        )
    for k, n in [("centres", 2463070), ("dimmer_centres", 2303204)]:
        assert sum(int(q[k]) for q in records("screen")) == n
    target = next(q for q in records("dimmer") if q["id"] == "W12_low2")
    assert [
        int(target[k])
        for k in ["both_search", "both_extra", "controls", "at_least_as_good"]
    ] == [31, 32, 38, 0]
    assert sum(q["at_least_as_bright_contrast"] == "0" for q in records("tip")) == 10
    assert [len(records(k)) for k in ("inset", "offset", "works")] == [14, 6, 10]
    assert [
        q["to_W12_low2_m"] for q in records("sketch") if q["omitted"] == "none"
    ] == ["220.6", "241.4", "229.2", "169.0"]
    assert all(q["shape"] == "patch" for q in records("inner"))
    assert all(int(q["shared_search"]) <= 2 for q in records("around"))
    views = records("viewpoints")
    key = ("group", "buffer_m", "index", "lens", "horizon")
    for name in ["span", "joint"]:
        assert all(
            all(a[k] == b[k] for k in key)
            for a, b in zip(views, records(name), strict=True)
        )
    joint = [q for q in records("joint") if q["rmse_px"]]
    assert len(joint) == 740
    assert all(
        abs(float(q["left_col"]) - 75) <= 30 and abs(float(q["right_col"]) - 310) <= 30
        for q in joint
    )
    for lens in ["rectilinear", "equidistant"]:
        for scope in ["base", "wide"]:
            best_view = min(
                (q for q in joint if q["lens"] == lens and q["horizon"] == scope),
                key=lambda q: float(q["rmse_px"]),
            )
            assert 429 <= float(best_view["nearest_C34_m"]) <= 443
    assert len({(q["X"], q["Y"]) for q in views}) == 284
    for (mode, h), best, local in zip(
        [
            ("rectilinear", "base"),
            ("rectilinear", "wide"),
            ("equidistant", "base"),
            ("equidistant", "wide"),
        ],
        [1.464, 1.216, 2.421, 2.345],
        [4.348, 3.108, 5.350, 4.208],
        strict=True,
    ):
        v = [q for q in views if q["lens"] == mode and q["horizon"] == h]
        assert len(v) == 284
        assert min(float(q["rmse_px"]) for q in v) == best
        assert (
            min(float(q["rmse_px"]) for q in v if float(q["nearest_C34_m"]) <= 25)
            == local
        )
    if out:
        for k in tables:
            assert rows(out / (k + ".csv")) == records(k), k
        print("All fifteen tables reproduced.")
    print("Release checks passed.")


def fetch(r, p, download, vector=False):
    if download and not p.exists():
        response = requests.get(r["url"], timeout=120)
        response.raise_for_status()
        payload = response.content
    else:
        payload = p.read_bytes()
    raw = (
        json.dumps(
            json.loads(payload)["features"], sort_keys=True, separators=(",", ":")
        ).encode()
        if vector
        else payload
    )
    if hashlib.sha256(raw).hexdigest() != r["sha256"]:
        raise ValueError(f"Input changed: {p}")
    if not p.exists():
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_bytes(payload)


def build(cache, tiles, tile, out, download):
    if out.resolve().is_relative_to(base / "data"):
        raise ValueError("Please use a separate output folder")
    out.mkdir(parents=True, exist_ok=True)
    cv.setNumThreads(1)
    for k in ["images", "wide", "history", "inset", "offset"]:
        for r in records(k):
            fetch(r, cache / "img" / (r["id"] + "-" + r["layer"] + ".jpg"), download)
    for r in records("sources") + records("works"):
        fetch(r, cache / "vec" / (r["layer"] + ".json"), download, True)
    for r in rows(base / "data/cape/lidar.csv"):
        if r["zone"] == "ferrato":
            fetch(r, tiles / (r["tile"] + "-dtm.zip"), download)
    coast = next(
        r
        for r in rows(base / "data/cape/sources.csv")
        if r["zone"] == "ferrato" and r["layer"].endswith("_marina")
    )
    fetch(coast, tiles / ("ferrato-" + coast["layer"] + ".json"), download, True)
    fetch(
        next(
            r
            for r in rows(base / "data/tides/sources.csv")
            if r["file"] == "N39E006.tif"
        ),
        tile,
        download,
    )
    dem = cache / "cat/dem"
    fetch(
        {
            "url": sky.url,
            "sha256": "c17084e7fc4339c56eab315c0383bc2ee9291b6768cea94674c021c3d8c2fad2",
        },
        dem,
        download,
    )
    fetch(
        {
            "url": "https://www.fastionline.org/files/original/ddc27018134118651e6a75e98a38cb58eec87884.pdf",
            "sha256": "0e013d22fd893e9c9c483f6e9431ea3fae246da3f502526145b0c1d87d28f476",
        },
        cache / "santadi.pdf",
        download,
    )
    print("All file input hashes matched.", flush=True)
    plan.plan(tile, out)
    scan.run(cache / "img", out, tile)
    tip.run(cache / "img", out)
    sky.run(tiles, dem, out)
    rocks.run(tiles, dem, out)
    span.run(tiles, out)
    sketch.run(out)
    inner.run(cache / "img", out)
    check(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("cache", "out", "tile", "cape"):
        p.add_argument("--" + k, type=Path)
    p.add_argument("--download", action="store_true")
    args = p.parse_args()
    if args.cache:
        if not args.out:
            p.error("--cache requires --out")
        build(
            args.cache,
            args.cape or args.cache / "ground",
            args.tile or args.cache / "N39E006.tif",
            args.out,
            args.download,
        )
    else:
        check(args.out)
