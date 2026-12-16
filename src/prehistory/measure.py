"""Compare fixed radial and linear signatures across co-registered map requests."""

import numpy as np, cv2

cv2.setNumThreads(1)


def signature(im, r):
    width = r["width"]
    # Reduce all input grids to 0.5 m sampling, then smooth to suppress small wavelets.
    n = 2 * width
    a = cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA)
    b, g, red = cv2.split(cv2.GaussianBlur(a, (11, 11), 2).astype("float32"))
    light = 0.32 * b + 0.68 * g

    def sample(u, v):
        x = np.rint((u + r["u"]) * 2 - 0.5).astype(int)
        y = np.rint((v + r["v"]) * 2 - 0.5).astype(int)
        assert x.min() >= 0 and y.min() >= 0 and x.max() < n and y.max() < n
        return light[y, x]

    if "radius" in r:
        t = np.arange(72) * np.pi / 36

        def ray(l, h):
            radii = np.linspace(l, h, 7)[:, None] * r["radius"]
            return sample(np.cos(t) * radii, np.sin(t) * radii).mean(axis=0)

        margin = ray(0.85, 1.18) - ray(0.1, 0.55)
        return dict(
            contrast=round(float(np.median(margin)), 2),
            positive=round(float((margin > 0).mean()), 3),
            surpassed="",
        )
    else:
        angles = np.radians(r["angle"] + np.arange(12) * 15)[:, None]
        d = np.linspace(-0.43, 0.43, 41)[None, :] * r["length"]

        def axis(f):
            return r["polarity"] * sample(
                np.cos(angles) * d - np.sin(angles) * f,
                np.sin(angles) * d + np.cos(angles) * f,
            )

        m = axis(0) - np.maximum(axis(-r["flank"]), axis(r["flank"]))
        scores = np.median(m, axis=1)
        return dict(
            contrast=round(float(scores[0]), 2),
            positive=round(float(np.mean(m[0] > 0)), 3),
            surpassed=int(np.sum(scores[1:] >= scores[0])),
        )
