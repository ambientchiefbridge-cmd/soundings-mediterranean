"""Draw a search grid and a comparison of scores from the published tables."""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

from strip import rows

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src/tides"))
import charts as c


def plot(source, target):
    def read(k):
        return rows(source / (k + ".csv"))

    c.im = Image.new("RGB", (1520, 1160), c.bg)
    c.g = ImageDraw.Draw(c.im)
    text = c.label
    text(
        60,
        38,
        "SOUNDINGS     /     SARDINIA                                       03     CAPO FERRATO",
        18,
        c.teal,
        True,
    )
    text(60, 76, "Three apparent rings at Cala sa Figu", 46, c.ink, True)
    text(
        60,
        146,
        "A strong match in the search grid changes when the images are aligned using exposed rocks.",
        25,
        c.muted,
    )
    text(60, 215, "Which groups held up?", 29, c.ink, True)
    text(60, 263, "Lowest count across 3 circles and 2 extra dates", 20, c.muted)
    g = {q["id"]: q for q in read("groups")}
    colors = ["#e4e8e5", "#b4d4cc", "#62ac9e", "#00685f"]

    def color(v):
        return colors[sum(v >= t for t in [7, 13, 19])]

    for x, lab, col in zip(
        [60, 176, 295, 425], ["0–6", "7–12", "13–18", "19–24"], colors, strict=True
    ):
        c.g.rectangle((x, 315, x + 23, 338), fill=col)
        text(x + 34, 316, lab, 17, c.ink, True)
    for f in read("frames") + read("north"):
        x = 68 + (int(f["X"]) - 551400) * 27 // 400
        y = 377 + (4359400 - int(f["Y"])) * 27 // 400
        v = g[f["id"]]["weakest_of_six"]
        if v:
            c.g.rectangle((x, y, x + 24, y + 24), fill=color(int(v)))
            text(x + 12, y + 12, v, 13, "white" if int(v) > 18 else c.ink, True, "mm")
        else:
            c.g.rectangle((x, y, x + 24, y + 24), outline="#b2c3be")
        if f["id"] in ("L06", "C12", "C34"):
            end = 338 if f["id"] != "C34" else 353
            c.g.line(
                (x + (26 if f["id"] == "L06" else 80), y + 12, end - 15, y + 12),
                fill=c.muted,
                width=1,
            )
            text(
                end,
                y + 10,
                {
                    "L06": "Colostrai",
                    "C12": "C12   /   scrub on land",
                    "C34": "C34   /   Cala sa Figu",
                }[f["id"]],
                18,
                c.ink,
                True,
                "lm",
            )
    text(351, 390, "N ↑", 19, c.teal, True)
    text(351, 531, "Each square is 400 m wide.", 18, c.muted)
    text(351, 563, "One empty square had", 18, c.muted)
    text(351, 589, "no qualifying group.", 18, c.muted)
    text(351, 660, "The land control at Palmavera", 18, c.muted)
    text(351, 686, "scored 17 out of 36.", 18, c.ink, True)
    text(351, 975, "Capo Ferrato", 18, c.muted)
    c.g.line((653, 210, 653, 1053), fill="#c3d1ce", width=2)
    text(698, 215, "The C34 group in 15 image products", 29, c.ink, True)
    text(
        698,
        263,
        "Directions matching the expected contrast, out of 72 per circle",
        20,
        c.muted,
    )
    text(953, 320, "At mapped centres", 19, c.ink, True, "ma")
    text(1298, 320, "After alignment", 19, c.ink, True, "ma")
    for x in [864, 953, 1042, 1209, 1298, 1387]:
        text(
            x,
            360,
            "ABC"[(x - (864 if x < 1100 else 1209)) // 89],
            17,
            c.muted,
            True,
            "mm",
        )
    h = read("history")
    reg = {q["layer"]: q for q in read("registration")}
    items = [
        ("54", "1954–55"),
        ("68", "1968"),
        ("77", "1977–78"),
        ("97", "1997"),
        ("98", "1998–99"),
        ("03", "2003"),
        ("ikonos", "IKONOS 05"),
        ("06", "2006–08"),
        ("10", "2010"),
        ("13", "2013"),
        ("16", "2016"),
        ("19", "2019"),
        ("coast", "2022 coast"),
        ("22", "2022"),
        ("25", "2025"),
    ]
    for i, (k, name) in enumerate(items):
        y = 398 + 42 * i
        text(698, y, name, 18, c.ink, k in ["06", "10"], "lm")
        before = [q["rays_of_72"] for q in h if q["layer"] == k]
        after = [reg[k][a] for a in "abc"]
        for start, vals in [(864, before), (1209, after)]:
            for j, v in enumerate(vals):
                x = start + 89 * j
                col = (
                    "#eeede8"
                    if not v
                    else colors[3]
                    if int(v) > 36
                    else colors[1]
                    if int(v) > 24
                    else colors[0]
                )
                c.g.rectangle((x - 43, y - 18, x + 42, y + 18), fill=col)
                text(
                    x,
                    y,
                    v or "–",
                    20,
                    "white" if col == colors[-1] else c.ink,
                    bool(v),
                    "mm",
                )
    text(
        698,
        1032,
        "Dark green exceeds 36. A dash marks a failed alignment check.",
        18,
        c.muted,
    )
    c.g.line((60, 1082, 1460, 1082), fill="#b4c9c5", width=2)
    text(
        60,
        1103,
        "The counts describe brightness patterns. They cannot identify stonework or establish an archaeological date.",
        21,
        c.ink,
        True,
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    c.im.save(target)


if __name__ == "__main__":
    plot(*map(Path, sys.argv[1:3]))
