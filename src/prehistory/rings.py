"""Exploratory search for annuli of pale seafloor surrounding a darker centre."""

import numpy as np, cv2

cv2.setNumThreads(1)


def preprocess(im):
    # 2.5 m working cells
    h, w = im.shape[:2]
    a = cv2.resize(im, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    b, g, r = cv2.split(a.astype("float32"))
    valid = (b + g + r < 739) & (b + g + r > 45)
    water = valid & (b - r > 16) & (g - r > 6) & (r < 146)
    # Suppress white coverage gaps and approximate footprint of the provider label.
    ok = valid.copy()
    ok[round(h * 0.228) : round(h * 0.272), round(w * 0.191) : round(w * 0.309)] = 0
    islands = np.uint8(valid & (~water))
    n, co, st, _ = cv2.connectedComponentsWithStats(islands)
    large = st[:, 4] >= 350
    large[0] = False
    dist = cv2.distanceTransform((~large[co]).astype("uint8"), cv2.DIST_L2, 5)
    safe = cv2.distanceTransform((water & ok).astype("uint8"), cv2.DIST_L2, 5)
    a = cv2.GaussianBlur(g * 0.66 + b * 0.34, (5, 5), 1.05)
    return a, water & ok, dist, safe


def annuli(g, water, x, y, r):
    # 24 radii. Compare a narrow local maximum against inner and outer discs.
    phi = np.arange(24) * np.pi / 12
    u, v = (
        r
        * k(phi)[None, :, None]
        * np.array([0.18, 0.42, 0.6, 0.8, 0.94, 1.08, 1.22, 1.47, 1.65, 1.84])[
            None, None, :
        ]
        for k in [np.cos, np.sin]
    )
    h, w = g.shape
    ix = np.rint(x[:, None, None] + u).astype("int32").clip(0, w - 1)
    iy = np.rint(y[:, None, None] + v).astype("int32").clip(0, h - 1)
    z = g[iy, ix]
    ok = water[iy, ix]
    inner = z[:, :, :3].mean(2)
    outer = z[:, :, 7:].mean(2)
    rim = z[:, :, 3:7]
    rim = (rim[:, :, :-1] + rim[:, :, 1:]) * 0.5
    peak = rim.max(axis=2)
    good = ok[:, :, :7].all(axis=2)
    valid = good & ok[:, :, 7:].all(axis=2)
    delta = peak - inner
    dif = np.where(
        valid, np.minimum(delta, peak - outer), np.where(good, delta * 0.35, -15)
    )
    arc = np.mean((dif >= 5) & good, axis=1)
    score = (
        np.mean(dif.clip(-8, 23), axis=1) * 0.7
        + np.mean(np.where(good, delta, -10).clip(-10, 30), axis=1) * 0.3
    ) * np.minimum(1, arc / 0.66)
    return score, arc, valid.mean(1)


def detect(im):
    g, water, d, s = preprocess(im)
    raw = []
    pixels = 0
    for r in [10, 14, 18, 22, 26, 30, 36]:
        v = (s > r * 0.68) & (d > r * 1.05) & (d < 112)
        m = round(1.84 * r) + 1
        v[:m] = 0
        v[-m:] = 0
        v[:, :m] = 0
        v[:, -m:] = 0
        if r == 10:
            pixels = int(v.sum())

        # Fast central dimming screen
        def box(a):
            return cv2.boxFilter(g, -1, (a, a))

        q = box(round(2 * r) + 1) - box(round(0.95 * r) | 1)
        v &= (q > 1.3) & (
            cv2.dilate(np.where(v, q, -100), np.ones((5, 5), "uint8")) <= q
        )
        y, x = np.where(v)
        if not len(y):
            continue
        score, arc, valid = annuli(g, water, x, y, r)
        for j in np.where((arc >= 0.33) & (score > 2) & (valid > 0.41))[0]:
            raw.append(
                dict(
                    x=int(x[j]),
                    y=int(y[j]),
                    radius=2.5 * r,
                    score=round(float(score[j]), 3),
                    arc=round(float(arc[j]), 3),
                    water=round(float(valid[j]), 3),
                    shore=round(float(d[y[j], x[j]]) * 2.5, 1),
                )
            )
    kept = []
    for a in sorted(raw, key=lambda k: -k["score"]):
        if any(
            (a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2
            < (max(a["radius"], b["radius"]) * 0.58) ** 2
            for b in kept
        ):
            continue
        kept.append(a)
    return dict(eligible=pixels, raw=len(raw), kept=kept[:20])
