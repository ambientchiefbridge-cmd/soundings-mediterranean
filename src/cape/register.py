import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from network import inspect

from strip import rows, save


def run(cache, out):
    imgs = {
        r["layer"]: cv.imread(str(cache / "micro" / ("trio-" + r["layer"] + ".jpg")))
        for r in rows(out / "set.csv")
    }

    def proxy(z):
        a = cv.resize(z, (560, 560), interpolation=cv.INTER_AREA)
        return cv.GaussianBlur(a[:, :, 1].astype("float32"), (0, 0), 3)

    ref = proxy(imgs["06"])
    # Two exposed rocks in the 2006-08 view. Windows are set independently of ring response.
    anchors = [(553656, 4351065, 7, 13), (553625, 4351036, 7, 6)]
    points = [
        (
            553800 + (int(q["column"]) - 479.5) / 2,
            4351000 - (int(q["row"]) - 479.5) / 2,
            float(q["radius"]),
        )
        for q in rows(out / "members.csv")
        if q["id"] == "C34"
    ]
    results = []
    for e, z in imgs.items():
        q = proxy(z)
        choices = []
        for x, y, w, h in anchors:
            i, j = 280 + 5 * (x - 553650), 280 - 5 * (y - 4351077)
            w, h = w * 5, h * 5
            tpl = ref[j - h : j + h, i - w : i + w]
            region = q[j - h - 40 : j + h + 40, i - w - 40 : i + w + 40]
            assert region.shape == (2 * h + 80, 2 * w + 80)
            vals = cv.matchTemplate(region, tpl, cv.TM_CCOEFF_NORMED)
            _, corr, _, (u, v) = cv.minMaxLoc(vals)
            choices.append((round(corr, 3), (u - 40) / 5, (v - 40) / 5))
        a, b = choices
        delta = np.hypot(a[1] - b[1], a[2] - b[2])
        accept = bool(
            min(a[0], b[0]) >= 0.65
            and delta <= 1.5
            and max(abs(i) for i in (*a[1:], *b[1:])) < 8
        )
        dx, dy = np.mean(choices, axis=0)[1:]
        counts = []
        if accept:
            for x, y, r in points:
                counts.append(
                    inspect(z, 56 + x - 553650 + dx, 56 + 4351077 - y + dy, r, -1)[1]
                )
        else:
            counts = [""] * 3
        results.append([e, *a, *b, round(float(delta), 2), int(accept), *counts])
    save(
        out / "registration.csv",
        [
            "layer",
            "east_corr",
            "east_right",
            "east_down",
            "west_corr",
            "west_right",
            "west_down",
            "disagreement_m",
            "usable",
            "a",
            "b",
            "c",
        ],
        results,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
