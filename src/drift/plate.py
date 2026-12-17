"""Compare fixed test spans on the bundled orthophotos. No depth inference."""

import argparse
import math
from pathlib import Path
from statistics import median

from ..shoals.plate import bar, dot, view, yellow
from ..tides import charts as c
from .run import figures, read


def plot(folder, output, heading, desc, panels):
    c.init(
        "SOUNDINGS     /     ADRIATIC SEA                                       SHALLOW WATER     /     "
        + output.upper(),
        heading,
        desc,
    )
    records = {r["id"]: r for table in ["segments", "shoals"] for r in read(table)}
    for i, (key, tag, title, path, x, y, spacing, w, lo, hi, fact, notes) in enumerate(
        panels
    ):
        left = 55 + 453 * i
        c.label(left, 198, tag, 17, c.teal, True)
        c.label(left, 229, title, 30, c.ink, True)
        record = records[key]
        angle = math.radians(float(record["angle"]))
        # x and y denote the test origin in metres from the image's northwest corner.
        length = 30 if "style" in record else 80
        u = math.cos(angle) * length / 2
        v = math.sin(angle) * length / 2
        if length == 30:
            x += u
            y += v
        p = view(
            str(path.resolve()),
            x / spacing,
            y / spacing,
            w,
            lo,
            hi,
            left,
            280,
            422,
            spacing,
        )
        for sign in (-1, 1):
            dot(p(u * sign, v * sign), yellow, 5)
        bar(left + 19, 678, round(422 * 30 / w), 30)
        c.label(left, 724, fact, 19, c.teal, True)
        for j, line in enumerate(notes):
            c.label(left, 757 + 26 * j, line, 20, c.ink)
    c.g.line((55, 850, 1385, 850), fill=c.gray, width=2)
    c.label(
        55,
        867,
        "DGU Croatia   /   Otvorena dozvola     •     North up. Local green-channel contrast. The two dots mark the ends of each test span.",
        18,
        c.muted,
    )
    c.im.save(folder / (output + ".png"))


def nozdra(folder):
    """Compare lengths without assigning a position to the mooring."""
    data = read("arc", figures.parent.parent / "data/shoals")
    fit = [float(q["diameter_m"]) for q in data]
    middle = median(
        float(q["diameter_m"]) for q in data if q["threshold_fraction"] == "0.5"
    )
    # Approximate nominal chain length in the 2020 pooled system description, p. 13.
    chain = 2.5
    c.init(
        "SOUNDINGS     /     KAPRIJE                                           VELA NOZDRA",
        "Could the chain alone have swept this arc?",
        "The county describes a short length of chain followed by rope. A simple test compares its reach with the visible outer edge.",
    )
    c.label(55, 201, "AERIAL VIEW     /     2014–16", 18, c.teal, True)
    view("O-2014-2016", 500, 508, 30, 45, 99, 55, 244, 564, 0.25)
    bar(78, 776, 94, 5)
    x = 675
    c.label(x, 201, "DIAMETER     /     METRES", 18, c.teal, True)
    scale = 33
    for j in range(0, 21, 5):
        px = x + scale * j
        c.g.line((px, 277, px, 545), fill=c.gray, width=2)
        c.label(px, 250, str(j), 19, c.muted, False, "ma")
    c.label(x, 296, "Chain alone, fully extended", 22, c.ink, True)
    c.g.rectangle((x, 338, x + scale * chain * 2, 372), fill=c.rust)
    c.label(x + scale * chain * 2 + 14, 355, "about 5 m", 21, c.rust, True, "lm")
    c.label(x, 424, "Fitted outside edge", 22, c.ink, True)
    c.g.rectangle((x, 466, x + scale * middle, 500), fill=c.teal)
    c.label(x + scale * middle - 15, 483, f"{middle:.2f} m", 20, c.bg, True, "rm")
    a, b = x + scale * min(fit), x + scale * max(fit)
    c.g.line((a, 520, b, 520), fill=c.ink, width=3)
    for j in (a, b):
        c.g.line((j, 514, j, 526), fill=c.ink, width=3)
    c.label(
        x,
        559,
        "The bar shows the median of seven images at the middle threshold.",
        19,
        c.muted,
    )
    c.label(
        x,
        587,
        f"The whisker spans all {len(fit)} fits, from {min(fit):.2f} to {max(fit):.2f} m.",
        19,
        c.muted,
    )
    c.label(x, 655, "What the comparison excludes", 25, c.teal, True)
    for i, s in enumerate(
        [
            "A single 2.5 m chain rotating about one fixed point cannot",
            "reach the whole fitted circumference. The block position,",
            "rope contact, older gear and seabed material remain unknown.",
        ]
    ):
        c.label(x, 702 + 32 * i, s, 22, c.ink)
    c.g.line((55, 850, 1385, 850), fill=c.gray, width=2)
    c.label(
        55,
        867,
        "DGU Croatia   /   Otvorena dozvola   •   North up. Local green-channel contrast.   •   Šibenik-Knin County, 2020 valuation summary, PDF p. 13.",
        18,
        c.muted,
    )
    c.im.save(folder / "nozdra.png")


def plates(folder):
    folder.mkdir(exist_ok=True, parents=True)
    nozdra(folder)
    plot(
        folder,
        "calibration",
        "Where a search for bright strips works and fails",
        "The first two locations have archaeological evidence. The third has a similar optical signal. All panels show 160 m across.",
        [
            (
                "Soline_b01",
                "KORČULA     /     2023",
                "Soline",
                figures.parent / "shoals/Soline-2023",
                466.5,
                583.5,
                0.60,
                160,
                60,
                148,
                "Known approach   /   4 of 7 stations",
                [
                    "The approach stands out in 2023.",
                    "It falls below the repeat threshold",
                    "when the older views are included.",
                ],
            ),
            (
                "Pasman_r01",
                "PAŠMAN     /     2024",
                "Neviđane",
                figures / "Pasman-2024",
                522.5,
                577.5,
                0.60,
                160,
                72,
                117,
                "Known shoal   /   8 of 9 stations",
                [
                    "A test that needs nearby land misses",
                    "this shoal. The offshore search ranks",
                    "it first in the reference square.",
                ],
            ),
            (
                "F24_r01",
                "HVAR     /     2014–16",
                "West of Dubca",
                figures / "F24-2014-2016",
                1127.5,
                672.5,
                0.60,
                160,
                68,
                118,
                "Offshore test   /   8 of 9 stations",
                [
                    "The longer strip passes in the first",
                    "three products. Only five stations",
                    "pass after two more views are added.",
                ],
            ),
        ],
    )
    plot(
        folder,
        "detail",
        "What changes when the test moves a few metres?",
        "All three strips pass in five image products. Each test was moved up to 2 m in both directions, giving 25 placements including the original.",
        [
            (
                "F24_b02",
                "HVAR     /     F24",
                "Near Brigove",
                figures / "F24_b02-lidar",
                125.5,
                124.5,
                0.25,
                135,
                75,
                146,
                "Short strip   /   25 of 25 pass",
                [
                    "The shorter test lies inside the long",
                    "strip on the first plate. Rough edges",
                    "and a rocky shore complicate it.",
                ],
            ),
            (
                "F22_b01",
                "HVAR     /     F22",
                "A sandy gap",
                figures / "F22_b01-lidar",
                125.5,
                124.5,
                0.25,
                135,
                56,
                143,
                "Short strip   /   25 of 25 pass",
                [
                    "The bright area widens into the bay.",
                    "Both ends fall in mapped sand. Even",
                    "a very stable result can look like this.",
                ],
            ),
            (
                "F47_r01",
                "MALI STON BAY     /     F47",
                "Off Školjić",
                figures / "F47_r01-lidar",
                125.5,
                124.5,
                0.25,
                135,
                36,
                68,
                "Offshore test   /   4 of 25 pass",
                [
                    "A diffuse band cuts across the frame.",
                    "Raising the contrast threshold by one",
                    "grey level removes all four passes.",
                ],
            ),
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    plates(parser.parse_args().folder)
