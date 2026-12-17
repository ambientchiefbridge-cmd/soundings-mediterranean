"""Submetre aerial survey of 45 Sardinian frames, starting on the 2022 coast mosaic."""

import csv
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from images import rows
from pyproj import Transformer

cv.setNumThreads(1)
geo = Transformer.from_crs(7791, 4326, always_xy=True)


def channel(im):
    b, g, r = cv.split(cv.GaussianBlur(im, (7, 7), 1.45).astype(np.float32))
    return 0.36 * b + 0.64 * g, (b - r > 7) & (g - r > 5) & (r < 150) & (g > 25)


def lines(im):
    a, w = channel(im)
    z = np.uint8(np.clip(125 + (a - cv.blur(a, (37, 37))) * 5, 0, 255))
    l = cv.createLineSegmentDetector().detect(z)[0]
    if l is None:
        return []
    l = l.reshape(-1, 2, 2)
    size = np.linalg.norm(l[:, 1] - l[:, 0], axis=1)
    keep = (size >= 33) & (size <= 510)
    l = l[keep]
    size = size[keep]
    if not len(l):
        return []
    d = (l[:, 1] - l[:, 0]) / size[:, None]
    m = np.stack([-d[:, 1], d[:, 0]], axis=1)
    centre = l.mean(1)
    pts = (
        centre[:, None, None, :]
        + d[:, None, None, :]
        * size[:, None, None, None]
        * np.linspace(-0.44, 0.44, 33)[None, None, :, None]
        + m[:, None, None, :] * np.arange(-18, 19)[None, :, None, None]
    )
    x, y = np.rint(pts).astype(int).transpose(3, 0, 1, 2)
    ok = (x >= 0) & (x < im.shape[1]) & (y >= 0) & (y < im.shape[0])
    x = x.clip(0, im.shape[1] - 1)
    y = y.clip(0, im.shape[0] - 1)
    wet = w[y, x] & ok
    v = a[y, x]
    items = []
    for side in [4, 7, 12]:
        mid = np.arange(18 - min(6, side - 2), 19 + min(6, side - 2))
        safe = (wet[:, mid] & wet[:, mid + side] & wet[:, mid - side]).mean(2) > 0.84
        for sig in (-1, 1):
            dif = sig * v[:, mid] - np.maximum(
                sig * v[:, mid - side], sig * v[:, mid + side]
            )
            score = (np.median(dif, axis=2) + np.percentile(dif, 25, axis=2)) / 2 * safe
            choice = score.argmax(1)
            top = score.max(1)
            for i in np.nonzero(top >= 2.0)[0]:
                xx, yy = centre[i] + m[i] * (mid[choice[i]] - 18)
                if min(xx, yy, im.shape[1] - xx, im.shape[0] - yy) < max(
                    40, size[i] * 0.45 + side + 2
                ):
                    continue
                items.append(
                    (
                        float(top[i] * np.sqrt(size[i] / 50)),
                        float(xx),
                        float(yy),
                        float(size[i]),
                        float(np.degrees(np.arctan2(d[i, 1], d[i, 0])) % 180),
                        sig,
                        side,
                    )
                )
    selected = []
    for e in sorted(items, reverse=True):
        if any((e[1] - c[1]) ** 2 + (e[2] - c[2]) ** 2 < 24**2 for c in selected):
            continue
        selected.append(e)
        if len(selected) >= 40:
            break
    return selected


def measure(light, x, y, length, angle, sign, side):
    a = np.radians(angle + 15 * np.arange(12))[:, None]
    u = length * np.linspace(-0.44, 0.44, 41)

    def trace(t):
        X = np.rint(x + u * np.cos(a) - t * np.sin(a)).astype(int)
        Y = np.rint(y + u * np.sin(a) + t * np.cos(a)).astype(int)
        return sign * light[Y.clip(0, len(light) - 1), X.clip(0, len(light) - 1)]

    d = trace(0) - np.maximum(trace(-side), trace(side))
    s = np.median(d, axis=1)
    return round(float(s[0]), 3), int((d[0] > 0).sum()), 1 + int((s[1:] >= s[0]).sum())


def run(cache, out):
    with out.open("w", newline="") as dest:
        w = csv.writer(dest)
        w.writerow(
            [
                "id",
                "X",
                "Y",
                "lon",
                "lat",
                "length",
                "angle",
                "sign",
                "flank",
                "score",
                "coast",
                "good22",
                "rank22",
                "older",
                "good19",
                "rank19",
            ]
        )
        for r in rows("frames"):
            k = r["id"]
            a, b = [cv.imread(str(cache / f"{k}-{ep}.jpg")) for ep in ("coast", "19")]
            if a is None or b is None:
                continue
            selected = lines(a)
            aa, bb = channel(a)[0], channel(b)[0]
            for j, (score, x, y, L, t, s, h) in enumerate(selected):
                X = round(int(r["X"]) + 0.4 * (x + 0.5) - 400, 2)
                Y = round(int(r["Y"]) - 0.4 * (y + 0.5) + 400, 2)
                lon, lat = geo.transform(X, Y)
                q = [measure(v, x, y, L, t, s, h) for v in [aa, bb]]
                w.writerow(
                    [
                        f"{k}_{j + 1:02d}",
                        X,
                        Y,
                        round(lon, 7),
                        round(lat, 7),
                        round(L * 0.4, 3),
                        round(t, 3),
                        s,
                        round(0.4 * h, 1),
                        round(score, 2),
                        *q[0],
                        *q[1],
                    ]
                )
            print(k, len(selected), flush=True)
            del a, b, aa, bb


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
