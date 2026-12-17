"""Fit a dark centre, incomplete bright collar and a shoreward connector."""

import cv2 as cv
import numpy as np
import rasterio as rio
from rasterio.transform import from_origin
from rasterio.warp import reproject

cv.setNumThreads(1)


def prepare(file, tile, X, Y, w):
    img = cv.imread(str(file))
    a = cv.resize(img, (w, w), interpolation=cv.INTER_AREA)
    b, g, r = cv.split(a.astype("float32"))
    blue = (b - r > 11) & (g - r > 4) & (r < 145)
    d = np.zeros((w // 10, w // 10), np.uint8)
    with rio.open(tile) as f:
        reproject(
            rio.band(f, 1),
            d,
            dst_transform=from_origin(X - w // 2, Y + w // 2, 10, 10),
            dst_crs="EPSG:3765",
        )
    wet = cv.resize((d == 80).astype("uint8"), (w, w), interpolation=cv.INTER_NEAREST)
    shore = cv.distanceTransform(wet, cv.DIST_L2, 5)
    good = blue & (wet > 0)
    good[
        w // 2 - int(0.046 * w) : w // 2 + int(0.046 * w),
        w // 2 - int(0.115 * w) : w // 2 + int(0.115 * w),
    ] = False
    z = cv.GaussianBlur(0.8 * g + 0.2 * b, (13, 13), 2.0)
    return z, good, shore


def rim(z, ok, X, Y, r):
    ang = np.radians(np.arange(32) * 11.25)
    ds = r * np.array([0.32, 0.57, 0.86, 1.0, 1.14, 1.42, 1.56])
    u = np.cos(ang[:, None]) * ds
    v = np.sin(ang[:, None]) * ds
    xx = np.int32(np.rint(X[:, None, None] + u))
    yy = np.int32(np.rint(Y[:, None, None] + v))
    e = z[yy, xx]
    clear = ok[yy, xx].all(axis=2)
    dif = np.minimum(
        e[:, :, 2:5].mean(axis=2)
        - np.maximum(e[:, :, :2].mean(axis=2), e[:, :, 5:].mean(axis=2)),
        25,
    )
    return np.where(clear, dif, -45)


def neck(z, ok, shore, X, Y, r, A):
    # Candidate bearings are clockwise from grid east.
    ax = np.cos(np.deg2rad(A[:, None, None]))
    ay = np.sin(np.deg2rad(A[:, None, None]))
    u = r * np.linspace(1.04, 1.62, 7)[None, :, None]
    v = r * np.array([-0.43, -0.31, -0.05, 0.05, 0.31, 0.43])
    xx = np.int32(np.rint(X[:, None, None] + u * ax - v * ay))
    yy = np.int32(np.rint(Y[:, None, None] + u * ay + v * ax))
    clear = ok[yy, xx].all(2)
    a = z[yy, xx]
    gap = a[:, :, 2:4].mean(2) - np.maximum(a[:, :, :2].mean(2), a[:, :, 4:].mean(2))
    gap = np.where(clear, gap, -45.0)
    tip = np.minimum.reduce(
        [
            shore[
                np.rint(Y + r * k * ay[:, 0, 0]).astype(int),
                np.rint(X + r * k * ax[:, 0, 0]).astype(int),
            ]
            for k in (1.66, 1.9, 2.15, 2.4, 2.65)
        ]
    )
    return gap, tip


def search(a, w, counts=None, key=None):
    z, ok, d = a
    # 2 m centre grid with an interior collar screen
    zz = cv.resize(z, (w // 2, w // 2), interpolation=cv.INTER_AREA)
    use = ok[1::2, 1::2]
    s = d[1::2, 1::2]
    all_peaks = []
    for r in [24, 32, 40, 48, 56]:
        use0 = use & (s > 1.13 * r) & (s < 2.65 * r)
        pad = max(60, int(r * 1.34) + 2)
        use0[:pad] = use0[-pad:] = use0[:, :pad] = use0[:, -pad:] = False

        def mean(rad, r=r):
            k = round(rad * r) | 1
            return cv.boxFilter(zz, -1, (k, k))

        val = mean(1.08) - mean(0.56)
        val[~use0] = -100
        yy, xx = np.where(
            (val > 1.4) & (val == cv.dilate(val, np.ones((11, 11), np.uint8)))
        )
        x, y = xx * 2 + 1, yy * 2 + 1
        ring = rim(z, ok, x, y, r)
        inds = np.where((ring > 2).sum(1) >= 7)[0]
        n = len(inds)
        if counts is not None:
            counts.append([key, r, int(use0.sum()), len(x), n, n * 32, 0])
        if not n:
            continue
        ids = np.repeat(inds, 32)
        A = np.tile(np.arange(32) * 11.25, n)
        strip, tip = neck(z, ok, d, x[ids], y[ids], r, A)
        m = (strip > 2).sum(1)
        if counts is not None:
            counts[-1][-1] = int(((tip <= 8) & (m >= 3)).sum())
        for i in np.where((tip <= 8) & (m >= 3))[0]:
            j = ids[i]
            n1 = int((ring[j] > 2).sum())
            n2 = int(m[i])
            quality = np.sqrt(
                np.maximum(ring[j], 0).mean()
                * np.maximum(strip[i], 0).clip(0, 25).mean()
            )
            score = float(quality) * np.sqrt(n1 * n2 / 224)
            all_peaks.append(
                (round(float(score), 4), int(x[j]), int(y[j]), r, float(A[i]), n1, n2)
            )
    out = []
    for t in sorted(all_peaks, reverse=True):
        if any(
            np.hypot(q[1] - t[1], q[2] - t[2]) < max(q[3], t[3]) * 0.75 for q in out
        ):
            continue
        out.append(t)
        if len(out) >= 10:
            break
    return out


def compare(a, x, y, r, angle):
    z, ok, d = a
    rin = rim(z, ok, np.array([x]), np.array([y]), r)[0]
    A = np.arange(32) * 11.25
    strip, tip = neck(z, ok, d, np.full(32, x), np.full(32, y), r, A)
    j = round(angle / 11.25) % 32
    contrast = np.maximum(strip, 0).clip(0, 25).mean(1)
    return [
        int((rin > 2).sum()),
        int((strip[j] > 2).sum()),
        round(float(contrast[j]), 2),
        int((contrast > contrast[j]).sum()),
        int((tip <= 8).sum()),
        int(((tip <= 8) & (contrast > contrast[j])).sum()),
        round(float(tip[j]), 1),
    ]
