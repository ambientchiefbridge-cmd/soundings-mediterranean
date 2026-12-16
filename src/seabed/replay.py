"""Recheck the release, or replay selected tiles from ICGC and Generalitat services."""

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

import cv2
import matching
import optical
import relief
import requests

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "seabed"


def load(name):
    with (DATA / (name + ".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


manifest = {r["file"]: r for r in load("imagery")}
grid = {r["id"]: r for r in load("grid")}
signals = load("signals")
controls = load("controls")
screens = load("screens")


def fetch(name):
    r = requests.get(name, timeout=120, headers=matching.UA)
    r.raise_for_status()
    return r.content


def image(k):
    p = cache / k
    m = manifest[k]
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        data = fetch(m["url"])
        if hashlib.sha256(data).hexdigest() != m["sha256"]:
            raise ValueError(f"Upstream bytes changed for {k}")
        p.write_bytes(data)
    assert hashlib.sha256(p.read_bytes()).hexdigest() == m["sha256"], k
    return cv2.imread(str(p), -1)


def inventory():
    p = cache / "human.json"
    source = json.loads((DATA / "inventory.json").read_bytes())
    if not p.exists():
        p.write_bytes(fetch(source["url"]))
    a = json.loads(p.read_bytes())
    assert len(a["features"]) == source["features"]
    return matching.tree_data(a)


def replay(k, t, f):
    g = grid[k]
    r = {q: int(g[q]) for q in ("X", "Y")}
    r["id"] = k
    d, h = (image("grids/" + k + i + ".png") for i in "dh")
    found = relief.features(d, h)
    for a in ["eligible", "raw", "nonblank"]:
        assert found[a] == int(g[a]), (k, a)
    assert len(found["kept"]) == int(g["retained"])
    by = {a["id"]: a for a in signals if a["key"] == k}
    for j, values in enumerate(found["kept"]):
        a = by[k + "-" + str(j + 1).zfill(2)]
        assert values == [
            float(a[col])
            for col in [
                "x",
                "y",
                "angle",
                "length",
                "measure",
                "prom",
                "red",
                "bg",
                "score",
            ]
        ] + [a["typ"]], (a["id"], values)
    v = [dict(id=a["id"], x=int(a["x"]), y=int(a["y"])) for a in by.values()]
    ref = {a["id"]: a for a in controls}
    for a in matching.compare(d, r, v, t, f):
        assert {k: str(w) for k, w in a.items()} == ref[a["id"]], a
    pick = optical.choose(d, r)
    assert bool(pick) == bool(g["photo_X"]), k
    if pick:
        assert all(pick[m] == float(g["photo_" + m]) for m in ["X", "Y", "score"])
        im = image("opt/" + k + ".jpeg")
        for a in [a for a in screens if a["id"] == k]:
            out = optical.scan(im, a["pass_name"] == "sens")
            hits = out.pop("hits")
            assert all(int(a[n]) == m for n, m in out.items()), (k, out)
            published = [
                z
                for z in load("optical")
                if z["id"][:4] == k and z["pass_name"] == a["pass_name"]
            ]
            assert len(published) == len(hits) == int(a["retained"])
            for hit, z in zip(hits, published):
                assert all(str(m) == z[n] for n, m in hit.items()), (k, z)
    print(k, "OK", len(v), "detections", flush=True)


def check():
    assert len(grid) == len(set((a["X"], a["Y"]) for a in grid.values())) == 104
    assert min(int(g["gap_m"]) for g in grid.values()) >= 500
    assert sum(int(a["eligible"]) for a in grid.values()) == 436877813
    assert sum(int(a["raw"]) for a in grid.values()) == 6368
    assert len(signals) == len(controls) == 893
    assert {a["id"] for a in signals} == {a["id"] for a in controls}
    assert sum(int(a["inside"]) for a in controls) == 117
    assert len(screens) == 194 and len(load("optical")) == 82
    assert len(manifest) == len(load("imagery"))
    points = {a["id"]: a for a in signals + load("optical")}
    profiles = load("profiles")
    assert len(profiles) == 147
    for key in set(a["id"] for a in profiles):
        b = [a for a in profiles if a["id"] == key]
        assert [int(i["offset_m"]) for i in b] == [-24, -12, -6, 0, 6, 12, 24]
        g = grid[key[:4]]
        q = points[key]
        x = int(float(q["X"]) - int(g["X"]) + 1500)
        y = int(int(g["Y"]) + 1500 - float(q["Y"]))
        for i in b:
            d = int(i["offset_m"])
            a = math.radians(float(i["axis_deg"]))
            u = round(x - d * math.sin(a))
            v = round(y + d * math.cos(a))
            assert (u, v) == (int(i["x"]), int(i["y"])) and f"&I={u}&J={v}&" in i[
                "source"
            ]
    matching.stats(controls)
    print(len(manifest), "maps,", len(profiles), "elevation samples, static checks OK")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tiles", nargs="*")
    p.add_argument("--cache", type=Path, default=ROOT / "scratch" / "seabed")
    p.add_argument("--all", action="store_true")
    p.add_argument("--overview", action="store_true")
    p.add_argument("--probes", action="store_true")
    p.add_argument("--covers", action="store_true")
    args = p.parse_args()
    cache = args.cache
    cache.mkdir(exist_ok=True, parents=True)
    check()
    if args.overview:
        for i in range(8):
            image(f"map{i}.png")
    if args.tiles or args.all:
        t, f = inventory()
        for k in grid if args.all else args.tiles:
            replay(k, t, f)
    if args.probes:
        for a in load("profiles"):
            z = float(fetch(a["source"]).decode().split(";")[1])
            assert round(z, 3) == float(a["elevation_m"]), a
    if args.covers:
        for a in load("cover"):
            m = matching.intersect(a["id"], a["url"], float(a["X"]), float(a["Y"]))
            assert any(
                v["covers"] and str(v["id"]) == a["polygon"] for v in m["match"]
            ), a
