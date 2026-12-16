"""One-metre Litto3D ridge search. Coordinates refer to node centres, in Lambert-93."""

from pathlib import Path
import cv2 as cv, numpy as np, hashlib, json, sys, csv
from pyproj import Transformer

cv.setNumThreads(1)
to_wgs = Transformer.from_crs(2154, 4326, always_xy=True)


def grid(path):
    with path.open("rb") as f:
        head = dict(f.readline().decode().lower().split() for _ in range(6))
        assert float(head["cellsize"]) == 1
        z = np.fromstring(f.read().decode(), sep=" ", dtype="float32").reshape(
            1000, 1000
        )
    if "xllcenter" in head:
        x, y = float(head["xllcenter"]), float(head["yllcenter"]) + 999
    else:
        x, y = float(head["xllcorner"]) + 0.5, float(head["yllcorner"]) + 999.5
    assert x.is_integer() and y.is_integer()
    x, y = int(x), int(y)
    return x, y, z


def candidates(z):
    valid = cv.erode(
        ((z > -17) & (z < -0.9)).astype("uint8"),
        np.ones((13, 13), "uint8"),
        borderType=cv.BORDER_CONSTANT,
        borderValue=0,
    )
    if valid.sum() < 100:
        return []

    def blur(a, s):
        return cv.GaussianBlur(a, (0, 0), s)

    clipped = np.clip(z, -18, 0)
    hill = blur(clipped, 0.8) - blur(clipped, 3)
    view = np.where(valid, np.clip(127 + hill * 330, 0, 255), 128).astype("uint8")
    l = cv.createLineSegmentDetector(cv.LSD_REFINE_STD).detect(view)[0]
    if l is None:
        return []
    l = l.reshape(-1, 4)
    d = l[:, 2:] - l[:, :2]
    lng = np.linalg.norm(d, axis=1)
    ok = (lng >= 15) & (lng <= 180)
    lng = lng[ok]
    d = d[ok] / lng[:, None]
    l = l[ok]
    if len(l) == 0:
        return []
    middle = (l[:, :2] + l[:, 2:]) * 0.5
    normal = np.stack([-d[:, 1], d[:, 0]], axis=1)
    # At each edge search for a crest within 3 m. Extend profiles to both sides.
    u = np.linspace(-0.45, 0.45, 31, dtype="float32")
    v = np.arange(-9, 10, dtype="float32")

    def axis(k):
        return (
            middle[:, k, None, None]
            + d[:, k, None, None] * lng[:, None, None] * u[None, :, None]
            + normal[:, k, None, None] * v[None, None, :]
        ).astype("float32")

    X = axis(0)
    Y = axis(1)

    def sample(a):
        return cv.remap(
            a,
            X.reshape(-1, len(v)),
            Y.reshape(-1, len(v)),
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_CONSTANT,
            borderValue=-9999,
        ).reshape(X.shape)

    p = sample(z)
    m = np.median(p, axis=1)
    offs = np.arange(6, 13)
    loc = np.argmax(m[:, offs] - (m[:, offs - 4] + m[:, offs + 4]) * 0.5, axis=1) + 6
    rows = []
    for i, j in enumerate(loc):
        f = p[i]
        b = f[:, j]
        left = f[:, j - 4]
        right = f[:, j + 4]
        if f.min() < -45 or f.max() > -0.2 or b.max() > -2.6 or b.min() < -15:
            continue
        r = b - (left + right) * 0.5
        relief = np.median(r)
        pos = np.mean(r > 0.08)
        if relief < 0.15 or pos < 0.71:
            continue
        cap = np.minimum(b - left, b - right)
        both = np.mean(cap > 0.05)
        if both < 0.45:
            continue
        x, y = middle[i] + normal[i] * (j - 9)
        slope = (b[-1] - b[0]) / (lng[i] * 0.9)
        rough = np.std(b - np.linspace(b[0], b[-1], len(b)))
        tilt = np.degrees(np.arctan2(-d[i, 1], d[i, 0])) % 180
        score = lng[i] * both * pos * min(0.65, relief) / (0.20 + rough)
        rows.append(
            [score, x, y, lng[i], tilt, np.median(b), relief, pos, both, rough, slope]
        )
    found = []
    for a in sorted(rows, reverse=True):
        if all(np.hypot(r[1] - a[1], r[2] - a[2]) > 10 for r in found):
            found.append(a)
    return [[round(float(v), 3) for v in a] for a in found]


def process(path):
    x, y, z = grid(path)
    # Input may be split into more than one dated file at a grid edge.
    a = (z < -2.6) & (z > -15)
    meta = [
        path.name,
        hashlib.sha256(path.read_bytes()).hexdigest(),
        x,
        y,
        int((z > -100).sum()),
        int(a.sum()),
    ]
    fits = []
    for i, row in enumerate(candidates(z)):
        X = round(x + row[1], 3)
        Y = round(y - row[2], 3)
        lon, lat = to_wgs.transform(X, Y)
        fits.append(
            [
                path.name,
                path.name[14:23]
                + "-"
                + path.name.split("_")[5]
                + "-"
                + str(i + 1).zfill(3),
                X,
                Y,
                round(lon, 7),
                round(lat, 7),
            ]
            + row
        )
    return meta, fits


def write(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def run(source, dest):
    dest.mkdir(exist_ok=True, parents=True)
    entries = []
    fits = []
    count = {}
    for f in sorted(source.glob("*_MNT_*.asc")):
        cache = f.with_suffix(".scan")
        if (
            not cache.exists()
            or json.loads(cache.read_bytes())[0][1]
            != hashlib.sha256(f.read_bytes()).hexdigest()
        ):
            cache.write_text(json.dumps(process(f)))
        m, lines = json.loads(cache.read_bytes())
        entries.append(m)
        fits += lines
        tag = f.name[14:23]
        if tag not in count:
            count[tag] = []
        count[tag].append(f)
    total = 0
    for files in count.values():
        if len(files) == 1:
            total += next(m[-1] for m in entries if m[0] == files[0].name)
        else:
            masks = []
            for f in files:
                _, _, z = grid(f)
                masks.append((z < -2.6) & (z > -15))
            total += np.logical_or.reduce(masks).sum()
    print(
        "grids / cells / shallow nodes / fits",
        len(entries),
        len(count),
        total,
        len(fits),
    )
    write(dest / "grids.csv", "file sha256 west north valid shallow", entries)
    write(
        dest / "ridges.csv",
        "file id X Y lon lat score col row length angle z prominence fraction both scatter slope",
        sorted(fits, key=lambda r: -r[6]),
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
