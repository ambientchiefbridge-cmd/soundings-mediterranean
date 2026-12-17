"""Make two diagnostic plates from the released DGU photos and measurements."""

import sys
from pathlib import Path

from pyproj import Transformer

from ..shoals.plate import bar, dot, view, yellow
from ..tides import charts as c
from .run import figures, read
from .testbed import coordinates


def panel(i, k, band, sign, y, tag, title, width, lo, hi, fact, notes, camera=False):
    left = 55 + 453 * i
    c.label(left, 198, tag, 17, c.teal, True)
    c.label(left, 229, title, 30, c.ink, True)
    r = next(v for v in read("routes") if v["id"] == k)
    q = next(
        v
        for v in read("scores" if sign else "longer")
        if v["id"] == k and int(v["band"]) == band and int(v.get("sign", 0)) == sign
    )
    u = int(q["along"])
    a = coordinates(r, u, int(q["side0"]))
    b = coordinates(r, u + (48 if sign else 96), int(q["side1"]))
    x, z = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if y == "2024":
        v = next(v for v in read("context") if v["id"] == k and v["series"] == y)
        cx, cy, w, pix = [int(v[t]) for t in ["X", "Y", "width", "pixels"]]
    else:
        cx, cy, w, pix = int(r["cx"]), int(r["cy"]), 860, 1720
    res = w / pix
    p = view(
        str((figures / (k + "-" + y)).resolve()),
        (w / 2 + x - cx) / res,
        (w / 2 + cy - z) / res,
        width,
        lo,
        hi,
        left,
        280,
        422,
        res,
    )
    for east, north in (a, b):
        dot(p(east - x, z - north), yellow, 5)
    if camera:
        # Camera occurrence HRBIF-Anonymous2023e-001133, public Darwin Core archive.
        px, py = Transformer.from_crs(4326, 3765, always_xy=True).transform(
            15.500827, 43.862288
        )
        tx, ty = p(px - x, z - py)
        d = 422 * 30 / width
        c.g.ellipse((tx - d, ty - d, tx + d, ty + d), outline="#ff967e", width=3)
        dot((tx, ty), "#ff967e", 6)
    bar(left + 19, 678, round(422 * 30 / width), 30)
    c.label(left, 724, fact, 19, c.teal, True)
    for j, line in enumerate(notes):
        c.label(left, 757 + 26 * j, line, 19, c.ink)


def finish(out, k):
    c.g.line((55, 850, 1385, 850), fill=c.gray, width=2)
    c.label(
        55,
        867,
        "DGU Croatia   /   Otvorena dozvola     •     North up. Local green-channel contrast. Yellow dots mark the two ends of each test.",
        18,
        c.muted,
    )
    c.im.save(out / (k + ".png"))


def plot(out):
    out.mkdir(exist_ok=True, parents=True)
    c.init(
        "SOUNDINGS     /     ADRIATIC SEA                                        01     CROSSINGS",
        "Which long strips survive a change of photograph?",
        "The same 33 stations span 96 m along each route. At least 25 must stand out from both sides in each follow-up image.",
    )
    panel(
        0,
        "J082",
        60,
        0,
        "lidar",
        "J082    /    PROKLJAN",
        "Stipanac",
        230,
        62,
        82,
        "4 of 4 follow-up images passed",
        [
            "The thin line is visible well beyond",
            "the test span. The crossing appears",
            "in the archaeological register.",
        ],
    )
    panel(
        1,
        "J009",
        60,
        0,
        "lidar",
        "J009    /    DUGI OTOK",
        "Lagnići",
        270,
        58,
        136,
        "3 of 3 usable images passed",
        [
            "The pale strip follows a mapped band",
            "of algae. Seagrass covers the two",
            "parallel lines 28 m away.",
        ],
    )
    panel(
        2,
        "J070",
        0,
        0,
        "lidar",
        "J070    /    MURTER",
        "Dužac",
        196,
        52,
        110,
        "1 of 3 usable images passed",
        [
            "A bright extension of the island tip",
            "varies across images. The habitat map",
            "also shows a change in vegetation.",
        ],
    )
    finish(out, "crossings")
    c.init(
        "SOUNDINGS     /     VRGADA                                               02     CAMERA COVERAGE",
        "The dark strip between Artina and Vrgada",
        "The same pair of yellow dots appears in all three panels. The centre panel shows the closest published drop-camera record.",
    )
    panel(
        0,
        "J041",
        -60,
        -1,
        "2011",
        "2011    /    DGU",
        "Early view",
        152,
        75,
        151,
        "17 of 17 stations passed",
        [
            "Several patches have similar tones.",
            "The middle strip narrows toward",
            "the larger patch to the northeast.",
        ],
    )
    panel(
        1,
        "J041",
        -60,
        -1,
        "lidar",
        "2022–23    /    DGU",
        "Survey position",
        242,
        65,
        146,
        "61 m to the nearest point on the line",
        [
            "The pink circle marks the reported",
            "30 m position uncertainty. The track",
            "could extend beyond the circle.",
        ],
        True,
    )
    panel(
        2,
        "J041",
        -60,
        -1,
        "2024",
        "2024    /    DGU",
        "Recent view",
        152,
        18,
        121,
        "17 of 17 stations passed",
        [
            "The strip persists. The photographs",
            "alone cannot show what lies beneath",
            "the dark surface.",
        ],
    )
    finish(out, "artina")


if __name__ == "__main__":
    plot(Path(sys.argv[1]))
