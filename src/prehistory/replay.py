"""Verify bundled photographs offline. Optionally repeat the full screening or field comparison."""

import argparse, csv, hashlib, io, zipfile
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

import cv2
import numpy as np
import requests
from pyproj import Transformer
from scipy.spatial import cKDTree
from rings import detect
from tracks import lines
from measure import signature
from water import testpoints

root = Path(__file__).resolve().parents[2]
data = root / "data" / "prehistory"
photos = root / "docs" / "early"


def records(name):
    with (data / (name + ".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def check(q, why):
    if not q:
        raise ValueError(why)


def download(row, p):
    if not p.exists():
        r = requests.get(row["url"], timeout=120)
        r.raise_for_status()
        check(sha(r.content) == row["sha256"], f"Source changed: {p.name}")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(r.content)
    check(sha(p.read_bytes()) == row["sha256"], str(p))


def verify():
    prof = {
        r["id"]: {k: float(v) for k, v in r.items() if v and k != "id"}
        for r in records("profiles")
    }
    xy = {r["id"]: (float(r["X"]), float(r["Y"])) for r in records("marks")}
    frames = records("imagery")
    for r in frames:
        sid = r["id"]
        p = prof[sid]
        p["width"] = int(p["width"])
        b = (photos / r["file"]).read_bytes()
        check(sha(b) == r["sha256"], r["file"])
        x0, y0, x1, y1 = map(
            float, parse_qs(urlsplit(r["url"]).query)["bbox"][0].split(",")
        )
        center = np.array([x0 + p["u"], y1 - p["v"]])
        check(np.allclose(center, xy.setdefault(sid, center), rtol=0, atol=0.011), sid)
        check(max(abs(x1 - x0 - p["width"]), abs(y1 - y0 - p["width"])) < 0.011, sid)
        result = signature(cv2.imdecode(np.frombuffer(b, "uint8"), 1), p)
        for k, v in result.items():
            check(str(v) == r[k], (r["file"], k, v, r[k]))
    check(
        set(prof) == {r["id"] for r in frames} == {r["id"] for r in records("habitat")},
        "Incomplete tables",
    )
    print(f"Checked {len(frames)} photographs and {len(prof)} profiles.")
    return xy


def survey(s):
    grid = records("windows")
    for a in records("water"):
        download(a, s / a["name"])

    @lru_cache(2)
    def img(k):
        return cv2.imread(
            str(s / "boxes" / (k + ("_2024.jpg" if k[0] == "N" else "_2023.jpg")))
        )

    out = []
    for r in grid:
        k = r["id"]
        download(r, s / "boxes" / f"{k}_{r['series']}.jpg")
        im = img(k)
        rings = detect(im)
        tracks = lines(im)
        check(
            rings["raw"] == int(r["raw"])
            and len(rings["kept"]) == int(r["rings"])
            and len(tracks) == int(r["lines"]),
            k,
        )
        for rows, m, tag in [(rings["kept"], 2.5, ""), (tracks, 1.25, "L")]:
            for n, a in enumerate(rows, 1):
                out.append(
                    dict(
                        key=k,
                        id=f"{k}-{tag}{n:02}",
                        region=r["region"],
                        X=float(r["X"]) - 1600 + m * (a["x"] + 0.5),
                        Y=float(r["Y"]) + 1600 - m * (a["y"] + 0.5),
                        **a,
                    )
                )
    expected = {a["id"]: a for a in records("marks")}
    check(len(out) == len(expected), "mark count")
    for r in testpoints(out, s, img):
        for k, v in r.items():
            w = expected[r["id"]][k]
            ok = str(v) == w
            if not ok and isinstance(v, (float, int)):
                ok = abs(float(w) - v) < 1e-6
            check(ok, (r["id"], k, v, w))
    print("Reproduced", len(out), "marks in", len(grid), "windows.")


def nearby(s, xy):
    tr = Transformer.from_crs(4326, 3765, always_xy=True)
    ref = {r["id"] for r in records("profiles")}
    for a in records("observations"):
        method = a["method"]
        path = s / (a["url"].split("habitat_mapping_")[1] + ".zip")
        if not path.exists():
            r = requests.get(a["url"], timeout=90)
            r.raise_for_status()
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(r.content)
        with zipfile.ZipFile(path) as z:
            b = z.read("occurrence.txt")
        check(sha(b) == a["sha256"], method + " archive changed")
        obs = list(csv.DictReader(io.StringIO(b.decode("utf-8-sig")), delimiter="\t"))
        tree = cKDTree(
            [
                tr.transform(float(f["decimalLongitude"]), float(f["decimalLatitude"]))
                for f in obs
            ]
        )
        field = {r["id"]: r for r in records("field") if r["method"] == method}
        count = 0
        for k, v in xy.items():
            dist, i = tree.query(v)
            if k not in ref and dist > 100:
                continue
            row = field[k]
            count += 1
            check(
                round(float(dist), 1) == float(row["distance_m"])
                and obs[i]["occurrenceID"] == row["occurrenceID"],
                (method, k),
            )
        check(count == len(field), method)
        print("Verified", count, method, "comparisons.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=root / "scratch" / "prehistory")
    p.add_argument(
        "--survey",
        action="store_true",
        help="Retrieve missing search frames and WorldCover tiles.",
    )
    p.add_argument(
        "--field", action="store_true", help="Retrieve missing occurrence archives."
    )
    args = p.parse_args()
    xy = verify()
    if args.survey:
        survey(args.cache)
    if args.field:
        nearby(args.cache, xy)
