"""Independently replay the maritime planning screen and point-in-polygon checks."""

import hashlib, json, sys
from pathlib import Path
import cv2, numpy as np, shapely.geometry as sg
from replay import ROOT, load, fetch


def screen(cache):
    q = {a["id"]: a for a in load("signals")}
    maps = load("reef-maps")
    assert {a["id"] for a in maps} == {a["key"] for a in q.values()}
    test = set()
    for r in maps:
        k = r["id"]
        p = cache / (k + ".png")
        if not p.exists():
            p.write_bytes(fetch(r["url"]))
        assert hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"], k
        im = cv2.imread(str(p), -1)
        assert im.shape == (600, 600, 4)
        near = cv2.dilate(im[:, :, 3], np.ones((3, 3), "uint8"))
        for a in q.values():
            if a["key"] == k and near[int(a["y"]) // 5, int(a["x"]) // 5]:
                test.add(a["id"])
    return test


def read(k, file, url):
    if not file.exists():
        file.write_bytes(fetch(url))
    q = next(a for a in load("signals") if a["id"] == k)
    pt = sg.Point(float(q["X"]), float(q["Y"]))
    f = json.loads(file.read_bytes())["features"]
    out = []
    for m in f:
        g = sg.shape(m["geometry"])
        if not g.covers(pt):
            continue
        z = m["properties"]
        out.append(
            dict(
                id=k,
                zone=z["NUM_POL"],
                reef=z["NOM_ESCULL"],
                year=z["ANY_INST"],
                production=z["N_MODPRD"],
                protection=z["N_MODPRT"],
                area_ha=round(z["SUP_POL"], 3),
                inside_m=round(pt.distance(g.boundary), 2),
                url=url,
            )
        )
    return out or [
        dict(
            id=k,
            zone="",
            reef="",
            year="",
            production="",
            protection="",
            area_ha="",
            inside_m="",
            url=url,
        )
    ]


if __name__ == "__main__":
    cache = (
        Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "scratch" / "seabed" / "oem"
    )
    cache.mkdir(exist_ok=True, parents=True)
    tests = screen(cache)
    expected = load("reefs")
    assert tests <= {a["id"] for a in expected}
    for k in {a["id"] for a in expected}:
        wanted = [a for a in expected if a["id"] == k]
        actual = read(k, cache / (k + "_OEM_ESCULLSARTIFICIALS.json"), wanted[0]["url"])
        assert [{x: str(y) for x, y in a.items()} for a in actual] == wanted, k
    print(
        "Map positives",
        len(tests),
        "inside",
        len({v["id"] for v in expected if v["zone"]}),
    )
