"""Independent checks at fixed fits and a same-window, coast-distance matched baseline."""

import csv
import io
import zipfile

from scipy.spatial import cKDTree

from detect import angle, compose, cv2, layers, np, smooth, test, toLL


def xyz(lat, lon):
    a, b = np.radians(lat), np.radians(lon)
    return (
        np.stack([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], axis=-1)
        * 6371000
    )


def db_of(pts):
    return cKDTree([xyz(p[0], p[1]) for p in pts])


def pleiades(path):
    with zipfile.ZipFile(path) as z:
        data = csv.DictReader(
            io.TextIOWrapper(z.open("data/gis/places.csv"), encoding="utf-8-sig")
        )
        out = []
        for d in data:
            try:
                a, b = (
                    float(d["representative_latitude"]),
                    float(d["representative_longitude"]),
                )
            except ValueError:
                continue
            if 27 < a < 48 and -10 < b < 41:
                out.append((a, b, d["id"], d["location_precision"]))
    return out


def validate(b, f, ms):
    v, w, _ = layers(b, f)
    z = smooth(v, w)
    out = []
    for m in ms:
        q, c, n = test(
            z,
            w,
            np.float32([m["x"]]),
            np.float32([m["y"]]),
            np.float32([m["a"]]),
            m["w"],
            m["f"],
            True,
        )
        out.append(dict(q=round(float(q[0]), 2) if q[0] > 0 else None, n=int(n.min())))
    return out


def baseline(b, ms, ports):
    # Same lattice, same fitted width and relative bearing. Match coarse mask edge distance.
    _, ws, _, _, wet = compose(b)
    dist = cv2.distanceTransform(wet.astype("uint8"), cv2.DIST_L2, 5)
    ok = (dist >= 4) & (dist <= 22)
    ok[:25] = ok[-25:] = False
    ok[:, :25] = ok[:, -25:] = False
    Y, X = np.where(ok[::2, ::2])
    Y *= 2
    X *= 2
    bins = (dist / 2).astype(int)
    rot = angle(wet)
    out = []
    for m in ms:
        x, y = m["x"], m["y"]
        ix = np.flatnonzero(bins[Y, X] == bins[y, x])
        rng = np.random.default_rng(m["index"])
        chosen = rng.choice(ix, min(2048, len(ix)), replace=False)
        xx, yy = X[chosen], Y[chosen]
        a = (rot[yy, xx] + (m["a"] - float(rot[y, x]))).astype("float32")
        keep = np.ones(len(chosen), bool)
        for mask in [wet, *ws]:
            n = test(
                dist,
                mask,
                xx.astype("float32"),
                yy.astype("float32"),
                a,
                m["w"],
                m["f"],
                True,
            )[2]
            keep &= n.min(1) >= 7
        xx, yy = xx[keep], yy[keep]
        lng, lat = toLL(b["zone"]).transform(b["X"] + 10 * xx + 5, b["Y"] - 10 * yy - 5)
        d = ports.query(xyz(lat, lng))[0]
        out.append(
            dict(
                eligible=len(d),
                near250=int((d <= 250).sum()),
                near500=int((d <= 500).sum()),
            )
        )
    return out


def rotations(b, f, ms):
    # Same dimensions and point, yaw in 15-degree steps. Count weak/invalid tests separately.
    v, w, _ = layers(b, f)
    z = smooth(v, w)
    out = []
    for m in ms:
        a = (m["a"] + np.deg2rad(np.arange(0, 360, 15))).astype("float32")
        q, _, n = test(
            z,
            w,
            np.full(24, m["x"], "float32"),
            np.full(24, m["y"], "float32"),
            a,
            m["w"],
            m["f"],
            True,
        )
        out.append(
            [
                None if nn < 7 else max(0, round(float(qi), 2))
                for qi, nn in zip(q, n.min(1))
            ]
        )
    return out


def boot(rows, radius=250):
    # Paired difference in fractions, cluster resampling at the window level.
    windows = {}
    for r in rows:
        diff = int(r["distance"] <= radius) - r["near" + str(radius)] / r["eligible"]
        windows.setdefault(r["key"], []).append(diff)
    sums = np.array([sum(v) for v in windows.values()])
    counts = np.array([len(v) for v in windows.values()])
    picks = np.random.default_rng(20190901).integers(len(sums), size=(10000, len(sums)))
    tests = sums[picks].sum(1) / counts[picks].sum(1)
    return np.percentile(tests, [2.5, 97.5]).tolist()
