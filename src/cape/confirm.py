"""Test frozen poses in two further mosaics and against local translations."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from rings import prep, rays

from strip import rows, save


def measure(images, x, y, r, s):
    v = s * rays(images, x, y, r)
    margin = v[:, 1] - np.maximum(v[:, 0], v[:, 2])
    good = margin > 0
    joint = good.all(0)
    return [int(q) for q in good.sum(1)] + [
        int(joint.sum()),
        min(int(a.sum()) for a in joint.reshape(4, 9)),
        *[round(float(a), 3) for a in np.median(margin, axis=1)],
    ]


def run(cache, out):
    results = []
    marks = rows(out / "rings.csv")
    for frame in (
        [{"id": "Palmavera", "X": 435956, "Y": 4494106}]
        + rows(out / "frames.csv")
        + rows(out / "north.csv")
    ):
        k = frame["id"]
        qs = [v for v in marks if v["id"].split("_")[0] == k]
        if not qs:
            continue
        ctl = k == "Palmavera"
        n = 320 if ctl else 960
        folder = cache / ("land" if ctl else "img")
        images, _ = prep(folder, k, ["16", "13" if ctl else "25"], n)
        if ctl:
            use = np.ones((n, n), "bool")
        else:
            _, use = prep(folder, k, ["coast", "19", "06"], n)
        mid = n // 2
        a, b = (16, 40) if ctl else (53, 104)
        use[mid - a : mid + a, mid - b : mid + b] = False
        use[:22] = use[-22:] = use[:, :22] = use[:, -22:] = False
        for q in qs:
            x = round((float(q["X"]) - int(frame["X"])) * 2 + mid - 0.5)
            y = round((int(frame["Y"]) - float(q["Y"])) * 2 + mid - 0.5)
            r, s = float(q["radius"]), int(q["sign"])
            metric = measure(images, x, y, r, s)
            controls = []
            for dist in [18, 24, 30]:
                for t in np.arange(24) * np.pi / 12:
                    i, j = (
                        x + round(2 * dist * np.cos(t)),
                        y + round(2 * dist * np.sin(t)),
                    )
                    if 0 <= i < n and 0 <= j < n and use[j, i]:
                        controls.append(measure(images, i, j, r, s)[2])
            nbeat = sum(c >= metric[2] for c in controls)
            results.append(
                [
                    q["id"],
                    *metric,
                    len(controls),
                    nbeat,
                    round(float(np.median(controls)), 1) if controls else "",
                ]
            )
    save(
        out / "checks.csv",
        [
            "id",
            "rays16",
            "rays_other",
            "both",
            "weakest_quadrant",
            "margin16",
            "margin_other",
            "neighbors",
            "tied_or_better",
            "median_neighbor",
        ],
        results,
    )


if __name__ == "__main__":
    cv.setNumThreads(1)
    run(*map(Path, sys.argv[1:3]))
