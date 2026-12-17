"""Approximate the search area in Benetti's freehand drawings. No point is a surveyed fix."""

import sys
from pathlib import Path

import numpy as np
from lag import base

sys.path.insert(0, str(base / "src/cape"))
from strip import rows, save

# East and south in pixels in a crop of the 1954 wide image starting at col 510, row 550.
controls = {
    "head": (94, 325),
    "upper": (437, 93),
    "north": (468, 266),
    "south": (377, 445),
    "barracks": (813, 145),
}
# Page 26, 144 dpi, origin upper left. Alternatives for the blunt northern point.
drawings = [
    (
        "29",
        {
            "head": (412, 265),
            "upper": (579, 226),
            "north": (550, 317),
            "south": (533, 342),
            "barracks": (721, 273),
        },
        (535, 331),
    ),
    (
        "29b",
        {
            "head": (412, 265),
            "upper": (579, 226),
            "north": (555, 296),
            "south": (533, 342),
            "barracks": (721, 273),
        },
        (535, 331),
    ),
    (
        "30",
        {"head": (414, 915), "north": (765, 1015), "south": (681, 1152)},
        (708, 1112),
    ),
    (
        "30b",
        {"head": (414, 915), "north": (737, 1069), "south": (681, 1152)},
        (708, 1112),
    ),
]


def fit(x, y, mask):
    a, b = x[mask], y[mask]
    u, v = a - a.mean(0), b - b.mean(0)
    # Least-squares similarity with positive determinant in image coordinates.
    dot = (u * v).sum()
    cross = (u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]).sum()
    m = np.array([[dot, cross], [-cross, dot]]) / (u * u).sum()
    return lambda z: (z - a.mean(0)) @ m + b.mean(0)


def run(out):
    target = next(r for r in rows(out / "dimmer.csv") if r["id"] == "W12_low2")
    tip = np.array([float(target["X"]), float(target["Y"])])
    dst = []
    for name, anchors, point in drawings:
        x = np.array(list(anchors.values()))
        y = np.array([controls[k] for k in anchors])
        for skip in ["none", *anchors]:
            mask = np.array([k != skip for k in anchors])
            project = fit(x, y, mask)
            c, r = project(point)
            xy = np.array(
                [454800 + (510.5 + c) * 16 / 7, 4398400 - (550.5 + r) * 16 / 7]
            )
            err = np.linalg.norm(project(x) - y, axis=1) * 16 / 7
            dst.append(
                [
                    name,
                    skip,
                    int(mask.sum()),
                    *xy.round(1),
                    round(float(np.sqrt((err[mask] ** 2).mean())), 1),
                    round(float(err[~mask][0]), 1) if skip != "none" else "",
                    round(float(np.linalg.norm(xy - tip)), 1),
                ]
            )
    save(
        out / "sketch.csv",
        [
            "drawing",
            "omitted",
            "landmarks",
            "X",
            "Y",
            "rms_landmarks_m",
            "omitted_error_m",
            "to_W12_low2_m",
        ],
        dst,
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
