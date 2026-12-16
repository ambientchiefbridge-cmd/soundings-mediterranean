"""Render the five terrain tests and unsmoothed source heights at Cabuel."""

import math
import sys
from pathlib import Path

from paths import gridmap, rows, window
from PIL import Image, ImageDraw, ImageFont
from terrain import paint


def font(size, bold=False):
    for name in (
        ("arialbd.ttf", "DejaVuSans-Bold.ttf")
        if bold
        else ("arial.ttf", "DejaVuSans.ttf")
    ):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    raise OSError("Install Arial or DejaVu Sans")


def draw(folder, dest, save):
    by = gridmap(dest)
    im = Image.new("RGB", (1480, 980), "#f8f7f1")
    g = ImageDraw.Draw(im)
    ink, muted, blue, gold = "#0d3039", "#426068", "#007365", "#ffd656"

    def label(x, y, t, size=20, color=ink, bold=False, align="la"):
        g.text((x, y), str(t), font=font(size, bold), fill=color, anchor=align)

    label(49, 30, "SOUNDINGS    /    FRANCE     •     SEABED SURVEY", 18, blue, True)
    label(49, 66, "Does the ridge continue to shore?", 44, ink, True)
    label(
        49,
        129,
        "White circles mark the search radius. Yellow lines show the first 40 m tested. Dots project the same heading to dry ground.",
        22,
        muted,
    )
    sites = ["Cap Nègre", "Pointe de Cabuel", "Roquebrune", "Le Lavandou", "Cap Nègre"]
    for i, r in enumerate(rows(dest / "follow.csv")):
        x, y = int(r["X"]), int(r["Y"])
        z = window(by, folder, x, y, 150)
        tile = Image.fromarray(paint(z)[:, :, ::-1].copy())
        h = ImageDraw.Draw(tile)
        t = math.radians(int(r["bearing"]))

        def pt(d, t=t):
            return (round(150 + math.cos(t) * d), round(150 - math.sin(t) * d))

        for w, col in [(5, ink), (3, "white")]:
            h.ellipse((130, 130, 170, 170), outline=col, width=w)
        h.line([pt(20), pt(60)], fill=ink, width=6)
        h.line([pt(20), pt(60)], fill=gold, width=3)
        for d in range(65, int(r["distance_from_rim"]) + 21, 6):
            a, b = pt(d)
            h.ellipse((a - 2, b - 2, a + 2, b + 2), fill=gold, outline=ink)
        h.rectangle((10, 262, 84, 293), fill=ink)
        h.line((22, 285, 72, 285), fill="white", width=3)
        h.text((47, 273), "50 m", anchor="mm", font=font(15, True), fill="white")
        left = 50 + 280 * i
        im.paste(tile.resize((260, 260), Image.Resampling.LANCZOS), (left, 183))
        label(left, 460, r["id"] + "   " + sites[i], 22, ink, True)
        label(
            left,
            493,
            r["source_raised"] + " of " + r["source_available"] + " sections raised",
            19,
            muted,
        )
    g.line((50, 541, 1430, 541), fill="#adbfbd", width=2)
    label(50, 565, "B    Pointe de Cabuel, Èze", 30, ink, True)
    label(50, 611, "Height above the higher flank, in metres", 20, muted)

    def Y(v):
        return round(826 - v * 205)

    for v in (0.8, 0.6, 0.4, 0.2, 0, -0.2):
        g.line(
            (112, Y(v), 975, Y(v)),
            fill=("#718c8e" if v == 0 else "#d8dfd9"),
            width=(2 if v == 0 else 1),
        )
        label(95, Y(v), f"{v:.1f}", 16, muted, False, "rm")
    for i, r in enumerate(
        t for t in rows(dest / "cross_sections.csv") if t["id"] == "B"
    ):
        x = 153 + 78 * i
        label(x, 894, r["from_rim_m"], 17, ink, False, "ms")
        if r["source_rise"]:
            v = float(r["source_rise"])
            g.rectangle(
                (x - 22, min(Y(v), 826), x + 22, max(Y(v), 826)),
                fill=blue if v > 0.12 else "#899b9b",
            )
        else:
            label(x, 818, "n/a", 15, muted, False, "ms")
    for x in range(112, 974, 13):
        g.line((x, Y(0.12), x + 6, Y(0.12)), fill="#b75920", width=2)
    label(
        544,
        909,
        "Distance from the test circle towards land (m)",
        18,
        muted,
        False,
        "ma",
    )
    label(1025, 624, "The ridge fades near land", 23, ink, True)
    for i, line in enumerate(
        [
            "Raw points clear the 0.12 m cutoff",
            "at 8 m and from 16 to 32 m. The last",
            "three sections fail. The first lacks",
            "enough returns for a comparison.",
            "",
            "The habitat survey maps rocky reef",
            "along 91% of the 40 m line.",
            "The profile provides no date.",
        ]
    ):
        label(1025, 670 + 28 * i, line, 20, muted)
    label(
        50,
        947,
        "Shom / IGN Litto3D PACA 2015   •   OFB habitat mapping   •   North up, 300 m across each map. Dark navy marks missing terrain.",
        16,
        muted,
    )
    save.parent.mkdir(parents=True, exist_ok=True)
    im.save(save)


if __name__ == "__main__":
    draw(*map(Path, sys.argv[1:4]))
