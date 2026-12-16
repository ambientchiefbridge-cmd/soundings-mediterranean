import cv2, numpy as np


def lines(im):
    # 1.25 m grid
    h, w = im.shape[:2]
    b, g, r = cv2.split(cv2.GaussianBlur(im, (5, 5), 1.15).astype("float32"))
    wet = (b - r > 12) & (g - r > 5) & (r < 165)
    wet[round(h * 0.448) : round(h * 0.552), round(w * 0.37) : round(w * 0.63)] = 0
    d = cv2.distanceTransform(wet.astype("uint8"), cv2.DIST_L2, 5)
    v = 0.32 * b + 0.68 * g
    z = np.clip(124 + (v - cv2.blur(v, (31, 31))) * 5.8, 0, 255).astype("uint8")
    l = cv2.createLineSegmentDetector().detect(z)[0]
    if l is None:
        return []
    l = l.reshape(-1, 2, 2)
    lens = np.linalg.norm(l[:, 1] - l[:, 0], axis=1)
    l = l[lens > 31]
    length = lens[lens > 31]
    if not len(l):
        return []
    center = l.mean(1)
    vec = (l[:, 1] - l[:, 0]) / length[:, None]
    perp = np.c_[-vec[:, 1], vec[:, 0]]
    grid = (
        center[:, None, None, :]
        + np.linspace(-0.43, 0.43, 19)[None, None, :, None]
        * np.minimum(length, 210)[:, None, None, None]
        * vec[:, None, None, :]
        + np.arange(-16, 17)[None, :, None, None] * perp[:, None, None, :]
    )
    x, y = np.rint(grid).astype(int).transpose(3, 0, 1, 2)
    x = x.clip(0, w - 1)
    y = y.clip(0, h - 1)
    a = v[y, x]
    inside = d[y, x] > 1.5
    best = np.zeros(len(l))
    shifts = best.copy()
    side = best.copy()
    sign = best.copy()
    for flank in [4, 8, 10]:
        mid = np.arange(16 - min(6, flank - 1), 17 + min(6, flank - 1))
        valid = (
            np.mean(
                inside[:, mid] & inside[:, mid - flank] & inside[:, mid + flank], axis=2
            )
            >= 0.79
        )
        for sgn in [1, -1]:
            rel = sgn * a[:, mid] - np.maximum(
                sgn * a[:, mid - flank], sgn * a[:, mid + flank]
            )
            score = (
                np.median(rel, axis=2) * 0.6 + np.percentile(rel, 25, axis=2) * 0.4
            ) * valid
            bidx = score.argmax(1)
            peak = score.max(1)
            sel = peak > best
            best[sel] = peak[sel]
            shifts[sel] = mid[bidx[sel]] - 16
            side[sel] = flank
            sign[sel] = sgn
    candidates = []
    for j in np.where(best > 2.6)[0]:
        x, y = center[j] + shifts[j] * perp[j]
        if not (20 < x < w - 20 and 20 < y < h - 20 and d[round(y), round(x)] > 3):
            continue
        score = best[j] * np.sqrt(min(140, length[j]) / 50)
        candidates.append(
            dict(
                x=round(float(x), 2),
                y=round(float(y), 2),
                length=round(float(length[j] * 1.25), 1),
                angle=round(float(np.degrees(np.arctan2(*vec[j][::-1])) % 180), 2),
                flank=side[j] * 1.25,
                polarity=int(sign[j]),
                score=round(float(score), 2),
            )
        )
    out = []
    for a in sorted(candidates, key=lambda r: -r["score"]):
        if any((a["x"] - c["x"]) ** 2 + (a["y"] - c["y"]) ** 2 < 38**2 for c in out):
            continue
        out.append(a)
        if len(out) == 15:
            break
    return out
