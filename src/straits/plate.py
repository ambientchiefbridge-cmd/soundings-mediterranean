"""Field plates based entirely on computed statistics."""

import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src/tides"))
import charts as c

bg, ink, grey, tide, clay = c.bg, c.ink, c.muted, c.teal, c.rust
grid = "#ccd8d6"
marine = "#35688b"


def start(title, line, tag):
    c.im = Image.new("RGB", (1480, 1070), bg)
    c.g = ImageDraw.Draw(c.im)
    label(60, 37, "SOUNDINGS    /    SARDINIA", 18, tide, True)
    label(1420, 37, tag, 18, tide, True, "ra")
    label(60, 80, title, 46, ink, True)
    label(60, 146, line, 23, grey)
    return c.g


label = c.label


def plot(src, out):
    def read(k):
        with (src / (k + ".csv")).open() as f:
            return list(csv.DictReader(f))

    out.mkdir(parents=True, exist_ok=True)
    g = start(
        "Cala del Vino from two angles",
        "At the mouth of the cove, breaking water and a pale strip appear in different places. The heights matter too.",
        "01    /    ALGHERO",
    )
    label(60, 211, "Where does the brightest part of each section fall?", 29, ink, True)
    rows = read("crossings")
    X = lambda d: 390 + (float(d) + 20) * 12.6
    for j in range(-20, 61, 10):
        x = X(j)
        g.line((x, 321, x, 545), grid, 2)
        label(x, 558, str(j) + " m", 17, grey, False, "ma")
    for key, title, col in [
        ("tower_line", "Two towers", clay),
        ("hill_line", "Tower and summit", marine),
    ]:
        x = X(rows[15][key])
        label(x, 273, title, 21, col, True, "ma")
        for y in range(303, 543, 12):
            g.line((x, y, x, y + 7), col, 3)
    for i, (e, txt, kind) in enumerate(
        [
            ("97", "1997", "crest"),
            ("25", "2025", "crest"),
            ("19", "2019", "pale strip"),
            ("coast", "2022", "pale strip"),
        ]
    ):
        y = 341 + i * 57
        label(62, y, txt, 23, ink, True, "lm")
        label(171, y, kind, 21, grey, False, "lm")
        vals = [int(r["peak_offset"]) for r in rows if r["layer"] == e]
        col = clay if i < 2 else tide
        g.line((X(min(vals)), y, X(max(vals)), y), col, 3)
        for v in sorted(set(vals)):
            x = X(v)
            r = 3 + 2.4 * vals.count(v) ** 0.5
            g.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=bg, width=1)
    label(
        60,
        603,
        "Larger circles mean more of the 31 overlapping sections. Dashed lines show the two projections at the middle section.",
        20,
        grey,
    )
    g.line((60, 654, 1420, 654), grid, 2)
    label(60, 684, "How far away would the view start to clear?", 29, ink, True)
    label(
        60,
        738,
        "Each bar ends where the farther point would just clear the nearer tower, assuming a 2 m eye height and an 8 m foreground tower.",
        21,
        grey,
    )
    X = lambda d: 408 + float(d) * 0.87
    for d in range(0, 1001, 200):
        x = X(d)
        g.line((x, 796, x, 923), grid, 2)
        label(x, 932, str(d) + " m", 17, grey, False, "ma")
    for i, (k, txt, col) in enumerate(
        [("tower", "Inland tower, 8 m", clay), ("hill", "Monte Doglia", marine)]
    ):
        n = next(
            int(r["first_centre_clear_m"])
            for r in read("thresholds")
            if r["anchor"] == "municipal"
            and r["target"] == k
            and r["eye_asl_m"] == "2"
            and r["foreground_added_m"] == "8"
            and r["rear_added_m"] in ("8", "0")
        )
        y = 823 + i * 68
        label(62, y, txt, 22, ink, True, "lm")
        g.rectangle((X(0), y - 11, X(n), y + 11), fill=col)
        label(X(n) + 15, y, f"{n} m", 23, col, True, "lm")
    label(
        62,
        1000,
        "Model distances from Acqua Chiara. Original tower heights and ancient sea level are unknown. No water depth is inferred.",
        20,
        grey,
    )
    c.im.save(out / "cove.png")
    g = start(
        "A thin line within the western band",
        "The shaded strip is the 16 m test. Each curve shows how much darker the line is than the darker of its two flanks.",
        "02    /    PUNTA MOLENTIS",
    )
    X = lambda u: 260 + (float(u) + 34) * 16
    g.rectangle((X(-8), 219, X(8), 887), fill="#e2eee8")
    for d in [-30, -20, -10, 0, 10, 20, 30]:
        g.line((X(d), 220, X(d), 890), grid, 1)
        label(X(d), 902, str(d) + " m", 18, grey, False, "ma")
    for i, (e, name) in enumerate(
        [
            ("97", "1997"),
            ("06", "2006–08"),
            ("16", "2016"),
            ("19", "2019"),
            ("coast", "2022 coast"),
            ("25", "2025"),
        ]
    ):
        vals = [
            (X(r["station_m"]), float(r["contrast"]))
            for r in read("track")
            if r["layer"] == e
        ]
        y = 280 + 108 * i
        g.line((X(-34), y, X(34), y), grey, 1)
        label(60, y, name, 22, ink, True, "lm")
        g.line([(x, y - v * 0.8) for x, v in vals], tide, 3)
        label(1375, y, "0", 16, grey, False, "lm")
    label(
        60,
        961,
        "Above zero, the line is darker than both flanks 1.5 m away. Its crosswise position was fitted within each image.",
        21,
        grey,
    )
    label(
        60,
        999,
        "Green-channel intensity, 0–255. Optical contrast alone cannot distinguish rock, seagrass and construction.",
        20,
        grey,
    )
    c.im.save(out / "filament.png")


if __name__ == "__main__":
    plot(*map(Path, sys.argv[1:3]))
