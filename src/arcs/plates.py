"""Make two field plates from released profiles and the original grids."""

import math
import sys
from pathlib import Path

import shapely as sh
from PIL import Image, ImageDraw
from rings import ref, rows

# rings adds the earlier survey modules to the import path.
# isort: split
from paths import window
from plot import font
from terrain import paint

ink = "#0b333f"
muted = "#47636b"
sea = "#007769"
gold = "#ffce58"
paper = "#faf8f1"
rust = "#b34922"


def page(title, heading, sub):
    im = Image.new("RGB", (1480, 1030), paper)
    g = ImageDraw.Draw(im)

    def label(x, y, text, size=20, color=ink, bold=False, align="la"):
        g.text((x, y), text, font=font(size, bold), fill=color, anchor=align)

    label(52, 34, title, 18, sea, True)
    label(52, 70, heading, 43, ink, True)
    label(52, 130, sub, 23, muted)
    return im, g, label


def tile(folder, name, x, y, h):
    left, top = [int(t) * 1000 for t in name.split("_")[2:4]]
    z = window({(left, top): name}, folder, x, y, h)
    assert (z > -100).all()
    return Image.fromarray(paint(z)[:, :, ::-1].copy())


def scale(im, m, h):
    g = ImageDraw.Draw(im)
    length = round(m * im.width / (2 * h + 1))
    g.rectangle((12, im.height - 61, 36 + length, im.height - 12), fill=ink)
    g.line((24, im.height - 24, 24 + length, im.height - 24), fill="white", width=3)
    g.text(
        (24 + length / 2, im.height - 40),
        str(m) + " m",
        font=font(16, True),
        fill="white",
        anchor="mm",
    )


def island(folder, hab, dest, save):
    im, g, label = page(
        "SOUNDINGS    /    NORTHERN CORSICA     •     RING B",
        "A raised rim around a gap in the seagrass",
        "In both 2018 flights the rim stands about 44 cm above the higher of two flanks, measured four metres either side.",
    )
    a = (
        rows(dest / "targets.csv")[1]
        if (dest / "targets.csv").exists()
        else rows(ref / "targets.csv")[1]
    )
    x, y, r = [int(a[k]) for k in ("X", "Y", "radius")]
    name = a["points"].replace("_PTS_", "_MNT_").replace(".xyz", ".asc")
    source = next(
        k["name"] for k in rows(ref / "habitat_queries.csv") if k["id"] == "B"
    )
    fc = sh.from_geojson((hab / source).read_bytes())
    for i, (h, size) in enumerate([(75, 435), (36, 435), (36, 435)]):
        t = tile(folder, name, x, y, h).resize((size, size), Image.Resampling.BICUBIC)
        drawer = ImageDraw.Draw(t)
        s = size / (2 * h + 1)
        m = (size - 1) / 2
        if i == 2:
            cut = sh.clip_by_rect(fc, x - h - 1, y - h - 1, x + h + 1, y + h + 1)
            for pol in sh.get_parts(sh.union_all(cut)):
                for c in [pol.exterior, *pol.interiors]:
                    drawer.line(
                        [(m + (u - x) * s, m - (v - y) * s) for u, v in c.coords],
                        fill=gold,
                        width=2,
                    )
        if i != 1:
            for theta in range(0, 360, 20):
                drawer.arc(
                    (m - r * s, m - r * s, m + r * s, m + r * s),
                    theta,
                    theta + 9,
                    "white",
                    3,
                )
        scale(t, 20 if i == 0 else 10, h)
        left = 52 + 470 * i
        im.paste(t, (left, 188))
        label(
            left,
            638,
            [
                "Several hollows in 150 m",
                "Lidar relief at the centre",
                "Mapped meadow edge in gold",
            ][i],
            21,
            ink,
            True,
        )
    g.line((52, 693, 1427, 693), fill="#bbcbca", width=2)
    label(52, 716, "Median elevation by distance from centre", 23, ink, True)

    def gx(r):
        return 125 + 29 * r

    def gy(v):
        return round(775 + (-v - 4.5) * 67)

    for z in (-4.5, -5, -5.5, -6, -6.5):
        y = gy(z)
        label(106, y, f"{z:.1f}", 16, muted, False, "rm")
        g.line((125, y, 925, y), fill="#d3dcdb")
    for r in range(0, 29, 4):
        label(gx(r), 939, str(r) + " m", 16, muted, False, "ms")
    points = [
        (gx(int(t["radius_m"])), gy(float(t["median_z"])))
        for t in rows(dest / "radial.csv")
        if int(t["radius_m"]) <= 28
    ]
    g.line(points, fill=sea, width=4)
    for i, (xx, yy) in enumerate(points):
        g.ellipse((xx - 5, yy - 5, xx + 5, yy + 5), fill=rust if i == 4 else sea)
    label(gx(8) + 9, gy(-4.57) - 25, "8 m rim", 16, rust, True)
    label(980, 716, "Two checks on the same circle", 23, ink, True)
    for j, line in enumerate(
        [
            "11 February       31 of 36 directions raised",
            "3 September    33 of 36 directions raised",
            "",
            "The habitat map puts the centre in a gap",
            "and 91% of the fitted rim in seagrass.",
            "The survey cannot show what lies under",
            "the vegetation or when it formed.",
        ]
    ):
        label(980, 762 + j * 27, line, 19, muted)
    label(
        52,
        980,
        "Shom – Collectivité de Corse – Dreal Corse, 2020    /    OFB Posidonia layer, 2022    /    North up. Heights in metres IGN78. White dashes mark the test circle.",
        16,
        muted,
    )
    im.save(save)


def cabuel(folder, dest, save):
    im, g, label = page(
        "SOUNDINGS    /    POINTE DE CABUEL     •     ÈZE",
        "Four days of laser measurements at Cap Estel",
        "The same 20 m stretch stands above both flanks on each survey day. Near the shore the difference is much smaller.",
    )
    a = rows(ref.parent / "channels/new/follow.csv")[1]
    x, y = int(a["X"]), int(a["Y"])
    name = a["points"].replace("_PTS_", "_MNT_").replace(".xyz", ".asc")
    z = window({(1052000, 6301000): name}, folder, x, y, 225)
    t = Image.fromarray(paint(z)[:, :, ::-1].copy()).resize(
        (688, 688), Image.Resampling.LANCZOS
    )
    s = 688 / 451

    def xy(a, b):
        return (round(344 + (a - x) * s), round(344 - (b - y) * s))

    def pt(d):
        angle = math.radians(200)
        return xy(x + (20 + d) * math.cos(angle), y + (20 + d) * math.sin(angle))

    p = ImageDraw.Draw(t)
    for k in rows(dest / "pins.csv"):
        xx, yy = xy(float(k["X"]), float(k["Y"]))
        p.ellipse((xx - 7, yy - 7, xx + 7, yy + 7), fill="white", outline=ink, width=2)
        p.text(
            (xx - 14 if xx > 400 else xx + 15, yy + 11),
            k["label"],
            font=font(18, True),
            fill="white",
            anchor="ra" if xx > 400 else "la",
            stroke_width=2,
            stroke_fill=ink,
        )
    p.line([pt(0), pt(44)], fill=ink, width=11)
    p.line([pt(0), pt(44)], fill="white", width=6)
    p.line([pt(14), pt(34)], fill=gold, width=8)
    p.text(
        (351, 310),
        "Ridge",
        font=font(19, True),
        fill="white",
        stroke_width=2,
        stroke_fill=ink,
    )
    scale(t, 50, 225)
    im.paste(t, (52, 193))
    label(52, 903, "White points mark published dive locations.", 20, ink, True)
    label(52, 936, "The gold segment marks the middle of our test line.", 19, muted)
    label(800, 198, "Height above the higher flank", 26, ink, True)
    label(800, 246, "Middle section, adjusted for the slope toward shore", 20, muted)
    points = [
        r
        for r in rows(dest / "cabuel.csv")
        if r["class"] == "both" and r["from_m"] == "14"
    ]
    for i, r in enumerate(points):
        yy = 321 + 81 * i
        delta = float(r["adjusted_rise_m"])
        label(800, yy, r["day"][8:] + " June", 20, ink, True, "lm")
        g.rectangle((908, yy - 15, 908 + 500 * delta, yy + 15), fill=sea)
        label(925 + 500 * delta, yy, f"{delta:.2f} m", 20, ink, True, "lm")
    g.line((800, 625, 1420, 625), fill="#b7c7c5", width=2)
    label(800, 659, "Can we place the camera?", 25, ink, True)
    for i, l in enumerate(
        [
            "The film shows a rock passage, then a grassy ledge.",
            "Three published dive markers are 139–214 m from the",
            "40 m test line. The video lacks a mapped track.",
            "",
            "A local check that pairs nearby returns gives median",
            "differences of 1–9 cm close to land. The elevated middle",
            "does not establish a continuous causeway.",
        ]
    ):
        label(800, 711 + 31 * i, l, 21, muted)
    label(
        52,
        982,
        "Shom / IGN Litto3D PACA 2015, acquired June 2012    /    North up. Dark navy indicates missing terrain. Dive references listed in pins.csv.",
        16,
        muted,
    )
    im.save(save)


if __name__ == "__main__":
    cache, dest, save = map(Path, sys.argv[1:4])
    save.mkdir(parents=True, exist_ok=True)
    island(cache / "blocks", cache / "ofb", dest, save / "ring.png")
    cabuel(cache / "cabuel", dest, save / "cabuel.png")
