"""Recheck the inlet with its straight row of point features removed from the search."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from scan import load, search, support

from strip import rows, save


def run(cache, out):
    # Patch centres on a 0.3 m request. The three peaks are selected on 06.
    marks = [(681, 500), (738, 824), (795, 1152)]
    stats = []
    for k in ["68", "97", "06"]:
        a = cv.imread(str(cache / ("sketch-" + k + ".jpg")))[:, :, 1].astype(float)
        h = cv.GaussianBlur(a, (0, 0), 1.6) - cv.GaussianBlur(a, (0, 0), 5.5)
        p = []
        for x, y in marks:
            sub = h[y - 15 : y + 16, x - 15 : x + 16]
            j, i = np.unravel_index(sub.argmax(), sub.shape)
            p.append((x + i - 15, y + j - 15))
        u, v, w = np.array(p) * 0.3
        stats.append(
            [
                k,
                *np.array(p).ravel(),
                *np.round(
                    [
                        np.linalg.norm(v - u),
                        np.linalg.norm(w - v),
                        np.linalg.norm(v - (u + w) * 0.5),
                    ],
                    2,
                ),
            ]
        )
    save(
        out / "row.csv",
        [
            "layer",
            "c1",
            "r1",
            "c2",
            "r2",
            "c3",
            "r3",
            "step1_m",
            "step2_m",
            "midpoint_error_m",
        ],
        stats,
    )
    # Mask variable modern lettering and the three points, including the radii used by each filter.
    Y, X = np.indices((480, 480))
    blocked = (abs(Y - 240) < 22) & (abs(X - 240) < 66)
    for x, y in marks:
        blocked |= np.hypot(X + 0.5 - (x + 0.5) * 0.3, Y + 0.5 - (y + 0.5) * 0.3) < 10
    dist = cv.distanceTransform((~blocked).astype("uint8"), cv.DIST_L2, 5)
    anchors = [
        (float(r["X"]), float(r["Y"]))
        for r in rows(out / "sketch.csv")
        if r["omitted"] == "none"
    ]
    local = (
        np.minimum.reduce(
            [np.hypot(X + 456680.5 - x, 4396519.5 - Y - y) for x, y in anchors]
        )
        <= 105
    )
    valid = local & (dist > 32)
    # Use one common subset on all dates. Mask margins also keep ray tests inside each inset.
    valid[:40] = valid[-40:] = valid[:, :40] = valid[:, -40:] = False
    z = load(cache, "sketch", ["97", "06", "13"])
    more = load(cache, "sketch", ["10", "16", "25"])

    six = ["97", "06", "13", "10", "16", "25"]
    other = np.stack(
        [
            cv.GaussianBlur(
                cv.resize(
                    cv.imread(str(cache / f"cross-{k}.jpg")),
                    (720, 720),
                    interpolation=cv.INTER_AREA,
                )[:, :, 1].astype("float32"),
                (7, 7),
                1.0,
            )
            for k in six
        ]
    )
    # The second request shifts the label away from the mid-inlet region.
    allowed = local & ~valid & (Y < 350) & (Y > 60)
    for x, y in marks:
        allowed &= np.hypot(X + 0.5 - (x + 0.5) * 0.3, Y + 0.5 - (y + 0.5) * 0.3) > 42
    extra = np.zeros((720, 720), bool)
    extra[330:, 120:600] = allowed[:390]
    tested = []
    for key, z1, z2, ok, x0, y0 in [
        ("sketch", z, more, valid, 456680.5, 4396519.5),
        ("cross", other[:3], other[3:], extra, 456560.5, 4396849.5),
    ]:
        for grade, both, x, y, t, r, s, a, b, c in search(z1, ok):
            num, shared, _ = support(z2, x, y, r, s, t)
            tested.append(
                [key, x0 + x, y0 - y, t, r, s, grade, a, b, c, both, *num, shared]
            )
    save(
        out / "inner.csv",
        [
            "window",
            "X",
            "Y",
            "shape",
            "scale_m",
            "sign",
            "score",
            "rays97",
            "rays06",
            "rays13",
            "shared_search",
            "rays10",
            "rays16",
            "rays25",
            "shared_check",
        ],
        tested,
    )
    save(
        out / "area.csv",
        ["local_m2", "unmasked_m2", "additional_m2", "retained"],
        [[int(local.sum()), int(valid.sum()), int(extra.sum()), len(tested)]],
    )
    # Check rims directly around the three point features, away from the cores.
    diag = []
    for point, (x, y) in zip(["north", "middle", "south"], marks, strict=True):
        for r in [5, 7, 9, 12, 16, 20]:
            for s in [-1, 1]:
                _, shared, _ = support(
                    other[:3],
                    (x + 0.5) * 0.3 + 119.5,
                    (y + 0.5) * 0.3 + 329.5,
                    r,
                    s,
                    "rim",
                )
                _, held, _ = support(
                    other[3:],
                    (x + 0.5) * 0.3 + 119.5,
                    (y + 0.5) * 0.3 + 329.5,
                    r,
                    s,
                    "rim",
                )
                diag.append([point, r, s, shared, held])
    save(
        out / "around.csv",
        ["point", "radius", "sign", "shared_search", "shared_check"],
        diag,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
