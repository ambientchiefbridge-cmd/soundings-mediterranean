"""Recheck the released photo profiles, survey gaps and optional laser distances."""

import sys, json, hashlib, argparse
import cv2, requests, numpy as np
from pyproj import Transformer
from shapely.geometry import LineString, Polygon
from build import root, rows, lookup, cases

sys.path.insert(0, str(root / "src/prehistory"))
from measure import signature
from rings import detect
from tracks import lines


def require(ok, item):
    if not ok:
        raise ValueError(item)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def verify():
    p = lookup("profiles")
    for r in rows("imagery") + rows("context"):
        b = (root / "docs/crossings" / r["file"]).read_bytes()
        require(digest(b) == r["sha256"], r["file"])
        if "contrast" not in r:
            continue
        a = {k: float(v) for k, v in p[r["id"]].items() if k != "id" and v}
        a["width"] = int(a["width"])
        q = signature(cv2.imdecode(np.frombuffer(b, "uint8"), 1), a)
        require(all(str(x) == r[k] for k, x in q.items()), r["file"])
    for a in cases():
        for r in a["frames"]:
            require((root / "docs" / r["file"]).is_file(), r["file"])
    print("Checked photo hashes, fixed measurements and viewer links.")


def fetch(a, path):
    if path.exists():
        return path.read_bytes()
    r = requests.get(a["url"], timeout=100)
    r.raise_for_status()
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(r.content)
    return r.content


def survey(s):
    hits = lookup("marks")
    n = 0
    for a in rows("windows"):
        k = a["id"]
        b = fetch(a, s / "boxes" / (k + "_2024.jpg"))
        require(digest(b) == a["sha256"], k)
        im = cv2.imdecode(np.frombuffer(b, "uint8"), 1)
        for records, tag in [(detect(im)["kept"], "R"), (lines(im), "L")]:
            for i, q in enumerate(records, 1):
                key = f"{k}-{tag}{i:02}"
                r = hits[key]
                require(all(abs(float(r[h]) - v) < 1e-6 for h, v in q.items()), key)
                n += 1
    require(n == len(hits), n)
    print("Checked", n, "raw fits.")


def geom(k):
    if k == "hvar":
        r = next(
            a for a in rows("marks", root / "data/prehistory") if a["id"] == "K045-L05"
        )
    else:
        r = lookup("marks")[
            {"vin": "Q048-L08", "krk": "Q014-L15", "unije": "Q063-L02"}[k]
        ]
    v = np.radians(float(r["angle"]))
    return (
        np.array([float(r["X"]), float(r["Y"])]),
        np.array([np.cos(v), -np.sin(v)]),
        float(r["length"]) / 2,
    )


def compare(s):
    xy, v, l = geom("hvar")
    target = LineString(xy + np.array([[-l], [l]]) * v)
    for k, dist in [("hhiSurveybay", 296.1), ("rasterbay", 510.8)]:
        row = next(r for r in rows("sources") if r["name"] == k)
        f = json.loads(fetch(row, s / k))["features"]
        require(len(f) == 1 and len(f[0]["geometry"]["rings"]) == 1, k)
        m = target.distance(Polygon(f[0]["geometry"]["rings"][0]))
        require(round(m, 1) == dist, k)
        print(k, round(m, 1), "m")


def laser(s):
    t = Transformer.from_crs(4326, 3765, always_xy=True)
    total = 0
    for a in rows("laser"):
        k = a["request"]
        xy, v, l = geom(k.split("_")[0])
        q = json.loads(fetch(a, s / "laser" / (k + ".json")))
        dist = np.inf
        n = 0
        for r in q["series"]:
            if not r.get("lat_lon_elev"):
                continue
            z = np.array(r["lat_lon_elev"])
            n += len(z)
            x, y = t.transform(z[:, 1], z[:, 0])
            x -= xy[0]
            y -= xy[1]
            d = (x * v[0] + y * v[1]).clip(-l, l)
            dist = min(dist, np.hypot(x - d * v[0], y - d * v[1]).min())
        require(
            int(a["points"]) == n
            and (not n or round(float(dist), 1) == float(a["min_m"])),
            k,
        )
        total += n
    print("Checked", total, "ATL24 positions.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--cache", type=__import__("pathlib").Path, default=root / "scratch/crossings"
    )
    for k in ["survey", "catalogue", "laser"]:
        p.add_argument("--" + k, action="store_true")
    a = p.parse_args()
    verify()
    if a.catalogue:
        compare(a.cache)
    if a.laser:
        laser(a.cache)
    if a.survey:
        survey(a.cache)
