"""Test whether the apparent rim is isolated from its wider surroundings."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np

from strip import rows, save


def inspect(z, x, y, r, sign, span=112):
    # Centre a 56 m square at 0.2 m spacing. Sampling does not increase source resolution.
    n = 281
    yx = (np.arange(n) - n // 2) / 5
    X, Y = np.meshgrid(yx, yx)
    d = np.hypot(X, Y)
    u = (x + X) * len(z) / span - 0.5
    v = (y + Y) * len(z) / span - 0.5
    q = cv.remap(
        z[:, :, 1].astype("float32"),
        u.astype("float32"),
        v.astype("float32"),
        cv.INTER_LINEAR,
    )
    g = cv.GaussianBlur(q, (0, 0), 1.5) * sign
    ang = np.arange(72) * np.pi / 36
    radii = r + np.array([-1.5, 0.0, 1.5])[:, None]
    val = cv.remap(
        g,
        (140 + 5 * radii * np.cos(ang)).astype("float32"),
        (140 + 5 * radii * np.sin(ang)).astype("float32"),
        cv.INTER_LINEAR,
    )
    score = val[1] - np.maximum(val[0], val[2])
    ring = abs(d - r) < 0.21
    far = d >= 3 * r
    inner = d < 0.4 * r
    result = []
    for quant in (0.25, 0.5, 0.75):
        threshold = np.quantile(g[ring], quant)
        n, labels = cv.connectedComponents((g >= threshold).astype("uint8"))
        counts = np.bincount(labels[ring], minlength=n)
        counts[0] = 0
        j = counts.argmax()
        mass = labels == j
        result.extend(
            [
                round(float(counts[j] / ring.sum()), 3),
                int((mass & far).any()),
                int((mass & inner).any()),
            ]
        )
    return [
        round(float(np.std(q)), 2),
        int((score > 0).sum()),
        round(float(np.median(score)), 2),
        *result,
    ]


def run(cache, out):
    marks = {r["id"]: r for r in rows(out / "rings.csv")}
    results = []
    for item in rows(out / "micro.csv"):
        k, e = item["id"], item["layer"]
        r = marks[k]
        x = 56 + float(r["X"]) - float(item["X"])
        y = 56 + float(item["Y"]) - float(r["Y"])
        img = cv.imread(str(cache / "micro" / f"{k}-{e}.jpg"))
        results.append([k, e, *inspect(img, x, y, float(r["radius"]), int(r["sign"]))])
    save(
        out / "links.csv",
        [
            "id",
            "layer",
            "green_sd",
            "rays_of_72",
            "median_margin",
            *[
                t + "_" + q
                for q in ("loose", "middle", "strict")
                for t in ("share", "extends", "fills")
            ],
        ],
        results,
    )
    controls = []
    for item in rows(out / "towers.csv"):
        if item["id"] != "Palmavera" or item["layer"] == "coast":
            continue
        e = item["layer"]
        img = cv.imread(str(cache / "land" / f"Palmavera-{e}.jpg"))
        for q in rows(out / "members.csv"):
            if q["id"] != "Palmavera":
                continue
            x = (int(q["column"]) + 0.5) * 0.5
            y = (int(q["row"]) + 0.5) * 0.5
            controls.append(
                [e, q["member"], *inspect(img, x, y, float(q["radius"]), -1, 160)]
            )
    save(
        out / "reference.csv",
        ["layer", "member"] + list(rows(out / "links.csv")[0])[2:],
        controls,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
