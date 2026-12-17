"""Render local intensity maps and diagnostic geometry from bundled data."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

from ..survey_tables import rows
from ..tides import charts as c
from .plan import root

source = root / "figures/shoals"
data = root / "data/shoals"
orange = "#ff943f"
yellow = "#ffe176"


def view(k, x, y, width, lo, hi, left, top, size, factor):
    # Metres from the selected map origin to plate coordinates, y points south.
    g = cv.imread(str(source / (k + ".jpg")))[:, :, 1].astype("float32")
    d = (np.arange(size) + 0.5 - size / 2) * width / size / factor
    X, Y = np.meshgrid(x + d - 0.5, y + d - 0.5)
    sm = cv.GaussianBlur(g, (5, 5), 0.85)
    z = cv.remap(sm, X.astype("float32"), Y.astype("float32"), cv.INTER_LINEAR)
    ramp = np.clip((z - lo) / (hi - lo), 0, 1)
    colors = [
        [6, 31, 48],
        [13, 72, 86],
        [55, 131, 134],
        [149, 198, 188],
        [242, 237, 207],
    ]
    arr = np.dstack(
        [
            np.interp(ramp, np.linspace(0, 1, 5), channel)
            for channel in zip(*colors, strict=True)
        ]
    )
    c.im.paste(Image.fromarray(np.uint8(arr)), (left, top))
    return lambda east, south: (
        left + size / 2 + size * east / width,
        top + size / 2 + size * south / width,
    )


def bar(x, y, length, m):
    c.g.rectangle([x - 9, y - 14, x + length + 65, y + 14], fill=c.ink)
    c.g.line([x, y, x + length, y], fill=c.bg, width=3)
    c.label(x + length + 9, y, f"{m} m", 16, c.bg, True, "lm")


def dot(p, color, r=4):
    x, y = p
    c.g.ellipse((x - r, y - r, x + r, y + r), fill=color, outline=c.ink, width=1)


def overview(dst):
    c.init(
        "SOUNDINGS     /     CENTRAL DALMATIA                                      01     PATTERNS IN THE SHALLOWS",
        "Two leads from fifty coastal squares",
        "Local green-channel intensity with north up. Pale areas are brighter in the source photo. Each panel has its own scale and contrast.",
    )
    entries = [
        (
            "Soline",
            "KNOWN NEOLITHIC SETTLEMENT",
            "Soline-2023",
            507.5 / 0.6,
            541.5 / 0.6,
            180,
            59,
            132,
            0.6,
            30,
        ),
        (
            "Mala Rina",
            "POSSIBLE LANDING",
            "B-2014-2016",
            500,
            500,
            100,
            48,
            139,
            0.25,
            20,
        ),
        (
            "Vela Nozdra",
            "OPEN ARC BY A MOORING FIELD",
            "O-2014-2016",
            500,
            508,
            40,
            54,
            102,
            0.25,
            5,
        ),
    ]
    notes = [
        [
            "Gold dots trace a pale strip leading",
            "toward land. Its bearing stayed strongest",
            "in seven products at the known site.",
        ],
        [
            "The search picked a pale strip in gold.",
            "The dark tongue marked in orange lies",
            "on a different bearing, closer to south.",
        ],
        [
            "Dots follow a fitted outer circle on its",
            "northern arc. The southern gap faces",
            "the side used by moored boats.",
        ],
    ]
    for i, (name, sub, k, x, y, w, lo, hi, f, m) in enumerate(entries):
        l = 55 + 453 * i
        c.label(l, 198, sub, 16, c.teal, True)
        c.label(l, 227, name, 29, c.ink, True)
        p = view(k, x, y, w, lo, hi, l, 282, 422, f)
        if i < 2:
            r, theta = (40, 135) if i == 0 else (24, 157.5)
            for d in np.linspace(1.04, 1.62, 7) * r:
                dot(
                    p(d * np.cos(np.deg2rad(theta)), d * np.sin(np.deg2rad(theta))),
                    yellow,
                )
            if i == 1:
                for d in range(12, 31, 2):
                    dot(
                        p(d * np.cos(np.deg2rad(117)), d * np.sin(np.deg2rad(117))),
                        orange,
                    )
        else:
            for th in np.deg2rad(np.arange(150, 395, 15)):
                dot(p(0.31 + 8.66 * np.cos(th), -0.78 + 8.66 * np.sin(th)), yellow, 3)
        bar(l + 19, 680, round(422 * m / w), m)
        c.g.rectangle((l + 333, 289, l + 413, 317), fill=c.ink)
        c.label(l + 403, 303, ("2023" if not i else "2014–16"), 17, c.bg, True, "rm")
        for j, t in enumerate(notes[i]):
            c.label(l, 727 + 27 * j, t, 20, c.ink)
    c.g.line((55, 834, 1385, 834), fill=c.gray, width=2)
    c.label(
        55,
        853,
        "Derived from DGU Croatia orthophotos under Otvorena dozvola.  •  Optical contrast alone cannot establish construction or age.",
        18,
        c.muted,
    )
    c.im.save(dst / "survey.png")


def boundaries(dst):
    c.init(
        "SOUNDINGS     /     KAPRIJE                                      02     CHANGE IN THE MOORING FIELD",
        "The older boundary comes closer to the arc",
        "The dark feature persists across photo products. The county published different field boundaries in 2011 and 2021.",
    )
    metrics = [r for r in rows(data / "arc.csv") if r["threshold_fraction"] == "0.5"]
    for i, yr in enumerate(["2011", "2014-2016", "2022"]):
        l = 55 + 360 * i
        r = next(r for r in metrics if r["series"] == yr)
        g = cv.imread(str(source / ("O-" + yr + ".jpg")))[445:571, 437:563, 1]
        lo, hi = np.percentile(g, [5, 94])
        view("O-" + yr, 500, 508, 38, lo, hi, l, 213, 335, 0.25)
        bar(l + 18, 524, 44, 5)
        c.label(l, 179, yr.replace("-2016", "–16"), 21, c.teal, True)
        c.label(l, 570, "Outer diameter   " + r["diameter_m"] + " m", 20, c.ink, True)
    c.label(1135, 181, "DIAMETER", 16, c.teal, True)
    for i, r in enumerate(metrics):
        c.label(
            1135,
            224 + i * 44,
            {"2014-2016": "2014–16", "lidar": "DOF LiDAR"}.get(
                r["series"], r["series"]
            ),
            18,
            c.muted,
        )
        c.label(1378, 224 + i * 44, r["diameter_m"] + " m", 18, c.ink, True, "ra")
    c.g.line([55, 627, 1385, 627], fill=c.gray, width=2)
    c.label(
        55, 649, "Distance from fitted centre toward the mooring field", 23, c.ink, True
    )
    c.label(
        55,
        688,
        "Bands span five coordinate transformations. The black line marks the fitted 8.9 m radius.",
        19,
        c.muted,
    )
    x = lambda m: 235 + 45 * m
    for dist in [0, 5, 10, 15, 20, 25]:
        c.label(x(dist), 724, str(dist) + " m", 15, c.muted, False, "ma")
        c.g.line((x(dist), 746, x(dist), 823), c.gray, 2)
    for i, year in enumerate(["2011", "2021"]):
        y = 763 + 43 * i
        color = c.rust if i == 0 else c.teal
        c.label(55, y, year + " field edge", 18, color, True, "lm")
        rng = [
            float(v["ring_centre_to_field_m"])
            for v in rows(data / "moorings.csv")
            if v["plan"] == year
        ]
        c.g.rectangle((x(min(rng)), y - 9, x(max(rng)), y + 9), fill=color)
        c.g.rectangle((x(max(rng)) + 10, y - 11, x(max(rng)) + 132, y + 11), fill=c.bg)
        c.label(
            x(max(rng)) + 16,
            y,
            f"{min(rng):.1f}–{max(rng):.1f} m",
            17,
            color,
            True,
            "lm",
        )
    c.g.line([x(8.875), 744, x(8.875), 827], c.ink, 3)
    c.label(
        55,
        851,
        "DGU Croatia, Otvorena dozvola  •  Šibenik-Knin County gazettes 8/2011 and 5/2021  •  Boundaries do not locate individual moorings.",
        18,
        c.muted,
    )
    c.im.save(dst / "mooring.png")


if __name__ == "__main__":
    dest = Path(sys.argv[1]) if len(sys.argv) > 1 else source
    dest.mkdir(parents=True, exist_ok=True)
    overview(dest)
    boundaries(dest)
