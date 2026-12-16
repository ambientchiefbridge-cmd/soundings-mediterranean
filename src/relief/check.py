"""Recreate field comparisons from the shared data, optionally refreshing HHI."""

from pathlib import Path
from datetime import datetime, timedelta, timezone
import csv, sys, hashlib, requests
import numpy as np, cv2 as cv
from shapely import LineString, Polygon, transform
from pyproj.transformer import TransformerGroup
from gaps import gaps
from scan import write

root = Path(__file__).resolve().parents[2]
d = root / "data/relief"
photos = root / "docs/relief"


def rows(k):
    with (d / (k + ".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def coord(r):
    t = np.deg2rad(float(r["angle"]))
    return np.array([float(r["X"]), float(r["Y"])]), np.array([np.cos(t), np.sin(t)])


def ptstats(fits):
    pp = rows("points")
    for id in dict.fromkeys(v["id"] for v in pp):
        r = fits[id]
        c, u = coord(r)
        n = np.array([-u[1], u[0]])
        p = np.array(
            [
                [
                    float(v[k])
                    for k in ["X", "Y", "z", "class", "gps", "intensity", "sensor"]
                ]
                for v in pp
                if v["id"] == id
            ]
        )
        w = (p[:, :2] - c) @ n
        s = (p[:, :2] - c) @ u
        assert (
            (p[:, 3] == 40).all()
            and (abs(s) < 0.45 * float(r["length"])).all()
            and (abs(w) < 6).all()
        )
        t = np.sort(p[:, 4])
        for times in np.split(t, np.where(np.diff(t) > 20)[0] + 1):
            # Adjusted GPS time as defined by Shom. GPS - UTC = 18 s on these dates.
            utc = datetime(1980, 1, 6, tzinfo=timezone.utc) + timedelta(
                seconds=float(1e9 + times[0] - 18)
            )
            for sensor in [2, 3]:
                mask = (
                    (p[:, 4] >= times[0]) & (p[:, 4] <= times[-1]) & (p[:, 6] == sensor)
                )
                if mask.sum() < 5:
                    continue
                bands = [p[mask & (abs(w - j) < 0.8), 2] for j in (-4, 0, 4)]
                yield [
                    id,
                    utc.isoformat(),
                    sensor,
                    int(mask.sum()),
                    *[len(b) for b in bands],
                    *[round(float(np.median(b)), 3) if len(b) else "" for b in bands],
                ]


def pod():
    r = next(r for r in rows("../crossings/marks") if r["id"] == "Q063-L02")
    c, v = coord(r)
    v[1] *= -1
    line = LineString([c + v * float(r["length"]) * sign * 0.5 for sign in [-1, 1]])
    tr = next(
        t
        for t in TransformerGroup(8677, 3765, always_xy=True).transformers
        if "MGI 1901 to ETRS89 (2)" in t.description
    )
    fields = [
        transform(
            Polygon(
                [
                    (float(r["Y_GK"]), float(r["X_GK"]))
                    for r in rows("plan")
                    if r["field"] == k
                ]
            ),
            tr.transform,
            interleaved=False,
        )
        for k in ["1", "2"]
    ]
    return line, fields


def contrast():
    # Q063-L02 uses image coordinates. Positive here means darker than BOTH flanks.
    theta = np.deg2rad(104.5)
    for r in rows("../crossings/imagery"):
        if r["id"] != "Q063-L02":
            continue
        f = photos.parent / "crossings" / r["file"]
        assert digest(f) == r["sha256"]
        img = cv.resize(cv.imread(str(f)), (840, 840), interpolation=cv.INTER_AREA)
        b, g, _ = cv.split(cv.GaussianBlur(img, (11, 11), 2).astype("float32"))
        light = 0.32 * b + 0.68 * g
        s = np.linspace(-0.43, 0.43, 41) * 59.9

        def strip(w):
            x = np.rint((134 + np.cos(theta) * s - np.sin(theta) * w) * 2 - 0.5).astype(
                int
            )
            y = np.rint((136 + np.sin(theta) * s + np.cos(theta) * w) * 2 - 0.5).astype(
                int
            )
            return light[y, x]

        z = np.minimum(strip(-10), strip(10)) - strip(0)
        assert round(float(np.median(z)), 2) == float(r["contrast"])
        yield [r["series"], round(float(np.median(z)), 2), int(sum(z > 0)), len(z)]


def test():
    f = {r["id"]: r for r in rows("ridges")}
    assert len(f) == 8663
    assert (
        len(rows("pairs")) == 156
        and sum(p["shape"] == "L" for p in rows("pairs")) == 20
    )
    assert len(rows("grids")) == 416 and len(rows("packages")) == 21
    assert len(rows("points")) == 10264
    assert list(gaps(d.parent, d)) == [
        (r["grid"], float(r["prior_m"])) for r in rows("separation")
    ]
    assert len(rows("separation")) == 402
    for q in rows("photos"):
        p = photos / (
            q["tag"] + "_" + q["layer"] + (".jpg" if q["layer"] == "now" else ".png")
        )
        if (d / (q["tag"] + ".npy")).exists() and not int(q["blank"]):
            assert digest(p) == q["sha256"], p
            assert cv.imread(str(p)) is not None
    for row in rows("habitat"):
        assert row["id"] in f
    line, fields = pod()
    comparisons = rows("podkujni")
    for row, g in zip(comparisons[1:], fields):
        assert round(line.distance(g), 3) == float(row["gap_m"])
        assert round(line.intersection(g).length, 3) == float(row["intersect_m"])
    if "--hhi" in sys.argv:
        rec = next(r for r in rows("catalogues") if r["name"] == "hhi")
        answer = requests.get(rec["url"], timeout=60)
        answer.raise_for_status()
        feature = answer.json()["features"][0]
        assert feature["attributes"]["recids"] == "OHI_2017_037"
        g = Polygon(feature["geometry"]["rings"][0])
        assert g.contains(line) and round(g.boundary.distance(line), 3) == float(
            comparisons[0]["inside_m"]
        )
    for k, header, records in [
        (
            "passes",
            "id utc sensor count n_minus n_centre n_plus z_minus z_centre z_plus",
            ptstats(f),
        ),
        ("pod-light", "series dark_margin positive total", contrast()),
    ]:
        values = list(records)
        if "--write" in sys.argv:
            write(d / (k + ".csv"), header, values)
        assert [list(v.values()) for v in rows(k)] == [
            [str(x) for x in v] for v in values
        ]
    print(
        "Verified the counts, prior areas, published IGN photographs, point medians, Podkujni profile and concession geometry."
    )


if __name__ == "__main__":
    test()
