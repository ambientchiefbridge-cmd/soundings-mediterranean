"""Apply the three-sided scan to the selected COG windows."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from functools import lru_cache

import cv2
import numpy as np
import pyproj

from acquire import array
from kernel import angle, smooth, test

cv2.setNumThreads(1)


@lru_cache(None)
def toLL(zone):
    return pyproj.Transformer.from_crs(32600 + zone, 4326, always_xy=True)


def layers(s, f):
    b, g, n = [array(s, f, k).astype("float32") for k in ["B02", "B03", "B08"]]
    possible = (n > 0) & (n < 1050) & (b > n + 10) & (g > n + 5)
    sample = n[possible]
    if len(sample) < 600:
        return np.zeros_like(b), possible & False, 0
    ref = np.percentile(sample, 30)
    water = possible & (n < ref + 175)
    C = 0.65 * g + 0.35 * b - n
    base = np.percentile(C[water], 25)
    return (C - base).astype("float32"), water, round(float(ref))


def compose(s):
    planes = [layers(s, f) for f in s["fs"][:3]]
    sigs, ws, refs = zip(*planes)
    wet = np.sum(ws, axis=0) >= 2
    count, label, stats, centres = cv2.connectedComponentsWithStats(
        wet.astype("uint8"), connectivity=4
    )
    keep = stats[:, 4] >= 2500
    keep[0] = False
    wet = keep[label]
    med = np.median(sigs, axis=0)
    return sigs, ws, refs, med, wet


def search(s):
    sigs, ws, refs, med, wet = compose(s)
    dist = cv2.distanceTransform(wet.astype("uint8"), cv2.DIST_L2, 5)
    ok = (dist >= 4) & (dist <= 22)
    ok[:25] = ok[-25:] = False
    ok[:, :25] = ok[:, -25:] = False
    Y, X = np.where(ok[::2, ::2])
    Y *= 2
    X *= 2
    out = dict(key=s["key"], centres=len(Y), water=int(wet.sum()), nir=refs, matches=[])
    if len(X) < 1:
        return out
    x = X.astype("float32")
    y = Y.astype("float32")
    a = angle(wet)[Y, X]
    z = smooth(med, wet)
    Q = np.full(len(x), -1000.0)
    W = Q.copy()
    A = Q.copy()
    F = Q.copy()
    for width in [12, 16, 20, 24]:
        for delta in [-30, -15, 0, 15, 30]:
            rot = a + np.float32(np.deg2rad(delta))
            for flare in (0, 0.18):
                q = np.concatenate(
                    [
                        test(
                            z,
                            wet,
                            x[i : i + 5000],
                            y[i : i + 5000],
                            rot[i : i + 5000],
                            width,
                            flare,
                        )
                        for i in range(0, len(x), 5000)
                    ]
                )
                wins = q > Q
                Q[wins] = q[wins]
                W[wins] = width
                A[wins] = rot[wins]
                F[wins] = flare
    # avoid reviewing barely positive noise
    out["positive"] = int((Q > 0).sum())
    done = np.zeros(wet.shape, "uint8")
    chosen = []
    for j in np.argsort(-Q):
        if Q[j] < 8:
            break
        X0 = int(X[j])
        Y0 = int(Y[j])
        if done[Y0, X0]:
            continue
        cv2.circle(done, (X0, Y0), 29, 1, -1)
        lng, lat = toLL(s["zone"]).transform(s["X"] + 10 * X0 + 5, s["Y"] - 10 * Y0 - 5)
        m = dict(
            x=X0,
            y=Y0,
            a=round(float(A[j]), 8),
            w=int(W[j]),
            f=float(F[j]),
            score=round(float(Q[j]), 2),
            lon=round(lng, 6),
            lat=round(lat, 6),
            scores=[],
        )
        chosen.append(m)
    for sig, mask in zip(sigs, ws):
        layer = smooth(sig, mask)
        for m in chosen:
            q = test(
                layer,
                mask,
                np.float32([m["x"]]),
                np.float32([m["y"]]),
                np.float32([m["a"]]),
                m["w"],
                m["f"],
            )[0]
            m["scores"].append(round(float(q), 2) if q > 0 else None)
    out["matches"] = chosen
    return out
