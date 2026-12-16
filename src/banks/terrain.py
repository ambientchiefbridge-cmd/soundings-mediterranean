"""Read overlapping terrain strips in Lambert-93. Never use no-data as a sounding."""

import cv2 as cv, numpy as np
from search import scan


def mosaic(folder, x, y, w, h):
    z = np.full((h, w), -99999.0, np.float32)
    for f in sorted(folder.glob("*_MNT_*.asc")):
        a, b = map(lambda s: 1000 * int(s), f.stem.split("_")[2:4])
        if a >= x + w or a + 1000 <= x or b <= y - h or b - 1000 >= y:
            continue
        xx, yy, t = scan.grid(f)
        assert (xx, yy) == (a, b)
        ox, oy = max(0, x - a), max(0, b - y)
        dx, dy = max(0, a - x), max(0, y - b)
        v = t[oy : oy + h - dy, ox : ox + w - dx]
        out = z[dy : dy + len(v), dx : dx + v.shape[1]]
        out[v > -100] = v[v > -100]
    return z


def paint(z):
    a = np.clip(z, -20, 1)
    s = cv.GaussianBlur(a, (0, 0), 1.1)
    dy, dx = np.gradient(s)
    shade = np.clip((1 + 3 * dy - 3 * dx) / np.sqrt(1 + dx * dx + dy * dy), 0.05, 1.9)
    color = np.stack(
        [
            np.interp(a, [-19, -13, -7, -4, -1, 0, 1], v)
            for v in [
                [68, 130, 165, 165, 177, 141, 88],
                [38, 85, 140, 184, 226, 202, 157],
                [12, 12, 21, 41, 135, 223, 195],
            ]
        ],
        -1,
    )
    im = np.clip(color * (0.37 + 0.63 * shade[:, :, None]), 0, 255).astype("uint8")
    im[z < -100] = (35, 28, 13)
    return im
