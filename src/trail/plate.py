"""Two independent checks of location, drawn from numerical observations."""

import sys
from pathlib import Path

from lag import base

sys.path.insert(0, str(base / "src/tides"))
import charts as c

from strip import rows


def draw(src, out):
    c.init(
        "SOUNDINGS    /    SARDINIA                                    LOCATION TESTS     •     17 DEC 2026",
        "Can we place the swimmer and the submerged tower?",
        "At Cala sa Figu the rock edges change the best fit. At Marceddì the two sketches give a search area with large errors.",
    )
    t = c.label
    g = c.g
    g.line((716, 191, 716, 802), c.gray, 2)
    t(55, 197, "01     CALA SA FIGU", 18, c.teal, True)
    t(55, 231, "Which rocks fit the filmed skyline?", 28, c.ink, True)
    t(55, 281, "Best skyline error in pixels, with rock edges constrained", 19, c.muted)
    v = rows(src / "joint.csv")
    for x, col, txt in [
        (58, c.rust, "Within 25 m of C34"),
        (318, c.teal, "Best of all viewpoints"),
    ]:
        g.rectangle((x, 327, x + 16, 343), fill=col)
        t(x + 27, 335, txt, 18, col, True, "lm")
    for i, (lens, h) in enumerate(
        [
            ("rectilinear", "base"),
            ("rectilinear", "wide"),
            ("equidistant", "base"),
            ("equidistant", "wide"),
        ]
    ):
        group = [
            q for q in v if q["lens"] == lens and q["horizon"] == h and q["rmse_px"]
        ]
        y = 393 + 83 * i
        t(55, y, lens.title(), 19, c.ink, True, "lm")
        t(
            55,
            y + 24,
            ("Narrow" if h == "base" else "Wide") + " tilt range",
            16,
            c.muted,
            False,
            "lm",
        )
        for j, col in enumerate([c.rust, c.teal]):
            b = min(
                float(q["rmse_px"])
                for q in group
                if j or float(q["nearest_C34_m"]) <= 25
            )
            a = y + j * 25
            x = 248 + 58 * b
            g.rectangle((248, a - 7, x, a + 7), fill=col)
            t(x + 11, a, f"{b:.3f}", 18, col, True, "lm")
    g.line((245, 700, 614, 700), c.gray, 2)
    for n in [0, 2, 4, 6]:
        t(248 + 58 * n, 708, str(n), 16, c.muted, False, "ma")
    t(55, 747, "Smaller errors fit better. Each best view lies 430–442 m", 19, c.ink)
    t(55, 774, "from C34. The model tests one surface frame.", 19, c.ink)
    t(757, 197, "02     MARCEDDÌ", 18, c.teal, True)
    t(757, 231, "Where did Benetti draw the circle?", 28, c.ink, True)
    t(757, 281, "Offsets in metres from the middle point in the row", 19, c.muted)

    def loc(x, y):
        return 1020 + (x - 456901.55) * 1.42, 568 - (y - 4396272.65) * 1.42

    def dot(x, y, r, col):
        g.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=c.bg, width=2)

    pos = next(q for q in rows(src / "row.csv") if q["layer"] == "06")
    axes = [
        loc(
            456680 + (float(pos["c" + str(i)]) + 0.5) * 0.3,
            4396520 - (float(pos["r" + str(i)]) + 0.5) * 0.3,
        )
        for i in (1, 2, 3)
    ]
    for i in [-100, 0, 100, 200]:
        x = 1020 + i * 1.42
        g.line((x, 323, x, 736), c.gray, 1)
        t(x, 746, str(i), 16, c.muted, False, "ma")
    for i in [-100, 0, 100, 150]:
        y = 568 - i * 1.42
        g.line((839, y, 1350, y), c.gray, 1)
        t(830, y, str(i), 16, c.muted, False, "rm")
    t(767, 324, "N", 17, c.ink, True)
    t(1347, 746, "E", 17, c.ink, True)
    g.line(axes, c.ink, 2)
    for full in (False, True):
        for q in rows(src / "sketch.csv"):
            if (q["omitted"] == "none") == full:
                x, y = loc(float(q["X"]), float(q["Y"]))
                dot(x, y, 10 if full else 6, c.teal if full else "#9bbeb7")
    for x, y in axes:
        g.rectangle((x - 5, y - 5, x + 5, y + 5), fill=c.ink)
    tip = next(q for q in rows(src / "dimmer.csv") if q["id"] == "W12_low2")
    x, y = loc(float(tip["X"]), float(tip["Y"]))
    dot(x, y, 9, c.rust)
    t(x - 16, y - 7, "Bright patch", 18, c.rust, True, "rm")
    t(x + 14, y + 16, "W12", 16, c.rust, False, "lm")
    t(1020, 424, "Three aligned points", 17, c.ink, True, "lm")
    t(1130, 494, "Four sketch fits", 17, c.teal, True)
    t(1130, 519, "with all landmarks", 17, c.teal)
    t(
        757,
        782,
        "Pale dots show what changes when one landmark is left out.",
        18,
        c.muted,
    )
    g.line((55, 818, 1385, 818), c.gray, 2)
    t(
        55,
        841,
        "The two coasts have separate histories. Neither location test dates a feature or establishes that people built it.",
        21,
        c.ink,
        True,
    )
    out.parent.mkdir(exist_ok=True, parents=True)
    c.im.save(out)


if __name__ == "__main__":
    draw(*map(Path, sys.argv[1:3]))
