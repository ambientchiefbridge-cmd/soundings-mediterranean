"""Field plates from profiles and group medians. No photographic pixels used."""

import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ink = "#10323e"
muted = "#466572"
teal = "#006e65"
rust = "#b34d1b"
bg = "#f9f7f1"
gray = "#d9e2df"


def label(x, y, s, size=20, color=ink, b=False, anchor="la"):
    for path in (
        ["arialbd.ttf", "DejaVuSans-Bold.ttf"] if b else ["arial.ttf", "DejaVuSans.ttf"]
    ):
        try:
            face = ImageFont.truetype(path, size)
            break
        except OSError:
            continue
    g.text((x, y), s, font=face, fill=color, anchor=anchor)


def init(top, title, desc):
    global im, g
    im = Image.new("RGB", (1440, 910), bg)
    g = ImageDraw.Draw(im)
    label(55, 36, top, 18, teal, True)
    label(55, 72, title, 40, ink, True)
    label(55, 133, desc, 22, muted)


def plot(src, dest):
    def read(name):
        with (src / (name + ".csv")).open(encoding="utf8") as f:
            return list(csv.DictReader(f))

    init(
        "SOUNDINGS     /     SARDINIA                                     01     OPTICAL TEST",
        "Two dark bands off Punta Molentis",
        "Each curve crosses the same 40 m of seabed. Dips show darker pixels. The pale gap between them recurs across decades.",
    )
    profile = read("profile")
    years = [
        "1954–55",
        "1968",
        "1977–78",
        "1997",
        "2006–08",
        "2016",
        "2019",
        "2022 coast",
        "2025",
    ]
    label(55, 203, "Photo series", 18, muted, True)
    label(1110, 203, "Both dark", 18, muted, True)
    label(1280, 203, "Rank of 12", 18, muted, True)
    for d in (-16, -6, 0, 6, 16):
        label(
            630 + d * 20,
            203,
            ("+" if d > 0 else "") + str(d) + " m",
            18,
            muted,
            True,
            "ma",
        )
    for d in (-6, 6):
        g.rectangle((630 + 20 * d - 20, 233, 630 + 20 * d + 20, 777), fill="#f5e4c4")
    for i, (name, rec) in enumerate(zip(years, read("double"))):
        y = 263 + 60 * i
        p = [float(a["green"]) for a in profile if a["series"] == rec["series"]]
        col = teal if rec["rank"] == "1" else muted
        g.line((226, y + 26, 1034, y + 26), gray, 1)
        label(55, y, name, 21, col, True, "lm")
        g.line(
            [
                (230 + 10 * j, y - 17 + (max(p) - v) * 38 / max(10, max(p) - min(p)))
                for j, v in enumerate(p)
            ],
            col,
            4,
            joint="curve",
        )
        label(1154, y, rec["positive45"] + " / 45", 21, col, True, "mm")
        label(1326, y, rec["rank"], 21, col, True, "mm")
    label(228, 796, "NE", 17, muted, True)
    label(1030, 796, "SW", 17, muted, True, "ra")
    label(
        55,
        838,
        "Curves scaled separately. Gold marks the test bands 12 m apart. The count uses 45 one-metre stations along the pair.",
        18,
        ink,
    )
    label(
        55,
        869,
        "Source     Regione Autonoma della Sardegna, regional aerial mosaics   /   Soundings measurements",
        17,
        muted,
    )
    im.save(dest / "pair.png")
    init(
        "SOUNDINGS     /     LAKE OHRID                               02     TIMBER RECORDS",
        "A change in oak pile size at Ploča Mičov Grad",
        "The two phases share a tree-ring chronology. Each point shows the median cross-section for one final ring year.",
    )
    years = read("annual")
    px = lambda year: 164 + (1430 - year) * 7.36
    py = lambda area: 700 - area * 1.64
    for y in range(0, 301, 50):
        g.line((140, py(y), 1360, py(y)), gray, 2)
        label(116, py(y), str(y), 18, muted, False, "rm")
    for t in range(1420, 1269, -20):
        label(px(t), 725, str(t), 18, muted, False, "ma")
    label(56, 178, "cm²", 19, muted, True)
    for p, left, right, med, col in [
        ("4a", 1424, 1389, 87.354, teal),
        ("5a", 1315, 1270, 207.5, rust),
    ]:
        g.line((px(left), py(med), px(right), py(med)), col, 3)
        label((px(left) + px(right)) / 2, 278, "Phase " + p, 23, col, True, "ma")
        label((px(left) + px(right)) / 2, 310, f"{med:.1f} cm²", 22, col, True, "ma")
    for r in years:
        x = px(int(r["last_rel_BCE"]))
        y = py(float(r["median_cm2"]))
        color = {"4a": teal, "4b": ink, "5a": rust}[r["phase"]]
        g.ellipse((x - 7, y - 7, x + 7, y + 7), color, bg, 1)
        if r["phase"] == "4b":
            g.line((x, y - 10, x, 311), ink, 1)
            label(x, 245, "Single pile 1177", 20, ink, True, "ma")
            label(x, 276, "189 cm²", 20, ink, False, "ma")
    label(
        752, 771, "Relative year BCE on the published chronology", 19, muted, True, "ma"
    )
    label(
        55,
        830,
        "Lines show the median across years. Only round, grade-a oak piles in Field 1 with a recorded outer edge are included.",
        19,
        ink,
    )
    label(
        55,
        867,
        "Source     Bolliger et al. (2023), EXPLO table S1, Zenodo 7882159, CC BY 4.0   /   Soundings analysis",
        17,
        muted,
    )
    im.save(dest / "oak.png")


if __name__ == "__main__":
    plot(*map(Path, sys.argv[1:3]))
