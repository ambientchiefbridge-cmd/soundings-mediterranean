"""Screen underwater colour transitions for near-right-angle intersections."""

import math

import cv2
import numpy as np

cv2.setNumThreads(2)


def scan(a, short=False):
    b, g, r = [m.astype("float32") for m in cv2.split(a)]
    smooth = lambda im, n: cv2.GaussianBlur(im, (0, 0), n)
    water = (smooth(b - r, 4) > 6) & (smooth(g - r, 4) > 5) & (smooth(r, 3) < 167)
    safe = cv2.erode(np.uint8(water), np.ones((19, 19), "uint8"))
    luminance = smooth(0.35 * b + 0.65 * g, 1.7)
    residual = luminance - cv2.blur(luminance, (45, 45))
    mapped = np.clip(127 + 7 * residual, 0, 255).astype(np.uint8)
    lines = cv2.createLineSegmentDetector().detect(mapped)[0]
    result = dict(water_px=int(safe.sum()), lines=0, intersections=0, hits=[])
    if lines is None:
        return result
    L = lines.reshape(-1, 2, 2)
    lens = np.linalg.norm(L[:, 0] - L[:, 1], axis=1)
    sel = np.where(lens >= (16 if short else 32))[0]
    if not len(sel):
        return result
    v = L[sel]
    pts = (
        v[:, 0, None, :]
        + (v[:, 1, None, :] - v[:, 0, None, :]) * np.linspace(0, 1, 13)[None, :, None]
    )
    x, y = np.rint(pts).astype(int).transpose(2, 0, 1).clip(0, 1999)
    ok = np.mean(safe[y, x], axis=1) >= 0.92
    L = v[ok]
    lens = lens[sel][ok]
    result["lines"] = len(L)
    if len(L) < 2:
        return result
    line = (L[:, 1] - L[:, 0]) / lens[:, None]
    edges = np.transpose(L, (0, 1, 2)).reshape(-1, 2)
    from scipy.spatial import cKDTree

    pairs = cKDTree(edges).query_pairs(12 if short else 21, output_type="ndarray")
    found = []
    for i, j in pairs:
        m, n = i // 2, j // 2
        dot = abs(float(line[m] @ line[n]))
        if m == n or dot > 0.225:
            continue
        x, y = np.rint((edges[i] + edges[j]) / 2).astype(int)
        if min(x, y, 1999 - x, 1999 - y) < 45 or safe[y, x] == 0:
            continue
        distance = np.linalg.norm(edges[i] - edges[j])
        score = (
            (min(lens[m], 125) * min(lens[n], 125)) ** 0.5
            * (1 - dot)
            / (1 + distance / 24)
        )
        found.append(
            dict(
                x=int(x),
                y=int(y),
                score=round(float(score), 2),
                lengths_m=[round(float(k / 4), 2) for k in (lens[m], lens[n])],
                angle=round(math.degrees(math.acos(dot)), 1),
                edges=np.rint(L[[m, n]]).astype(int).tolist(),
            )
        )
    result["intersections"] = len(found)
    for v in sorted(found, key=lambda z: -z["score"]):
        if all(
            math.hypot(v["x"] - k["x"], v["y"] - k["y"]) > 150 for k in result["hits"]
        ):
            result["hits"].append(v)
        if len(result["hits"]) == 4:
            break
    return result


def choose(a, r):

    best = 0
    pick = None
    for i in range(6):
        for j in range(6):
            tile = a[i * 500 : i * 500 + 500, j * 500 : j * 500 + 500]
            v = tile[:, :, 3] > 0
            z = tile[:, :, 2]
            land = ((~v) | (z >= 191)).mean()
            shallows = ((z > 159) & (z <= 188) & v).mean()
            score = (
                shallows * min(1, land / 0.19) * min(1, ((z < 180) & v).mean() / 0.08)
            )
            if score > best and land > 0.06:
                best = score
                pick = dict(
                    id=r["id"],
                    X=r["X"] - 1250 + j * 500,
                    Y=r["Y"] + 1250 - i * 500,
                    score=best,
                )
    if best > 0.05:
        return pick
