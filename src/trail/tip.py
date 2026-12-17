"""Compare a fixed centre with the surrounding water through time."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from lag import base

sys.path.insert(0, str(base / "src/cape"))
from strip import rows, save


def run(cache, out):
    q = next(r for r in rows(out / "dimmer.csv") if r["id"] == "W12_low2")
    x, y = float(q["X"]), float(q["Y"])
    result = []
    for r in rows(base / "data/trail/history.csv"):
        if r["id"] != "mouth" or float(r["nonwhite"]) < 0.05:
            continue
        k = r["layer"]
        z = cv.imread(str(cache / f"mouth-{k}.jpg"))[:, :, 1]
        n = int(r["pixels"])
        assert z.shape == (n, n)
        scale = float(r["width"]) / n

        def contrast(x, y, n=n, r=r, scale=scale, z=z):
            j = n / 2 + (float(r["Y"]) - y) / scale - 0.5
            i = n / 2 + (x - float(r["X"])) / scale - 0.5
            a, b = round(j), round(i)
            t = np.arange(-36, 37)
            d = np.hypot(t[:, None] + a - j, t + b - i) * scale
            w = z[a - 36 : a + 37, b - 36 : b + 37]
            return float(np.median(w[d <= 4])), float(
                np.median(w[(d >= 7) & (d <= 12)])
            )

        c, v = contrast(x, y)
        controls = [
            np.subtract(*contrast(x + off * np.cos(theta), y + off * np.sin(theta)))
            for off in (22, 35)
            for theta in np.arange(24) * np.pi / 12
        ]
        result.append(
            [k, c, v, c - v, len(controls), sum(a >= c - v for a in controls)]
        )
    save(
        out / "tip.csv",
        [
            "layer",
            "inner",
            "outer",
            "difference",
            "nearby",
            "at_least_as_bright_contrast",
        ],
        result,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
