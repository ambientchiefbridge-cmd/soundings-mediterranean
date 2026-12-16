"""Render metric maps from elevations, derived masks and the search tables."""

import sys, numpy as np
from pathlib import Path
from joins import endpoints
from audit import records
from giens import load, search, mosaic
from terrain import paint
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache

ink = "#102e39"
paper = "#f7f6ef"
navy = "#0c2430"
ochre = "#ffd55e"
white = "#ffffff"


@lru_cache(None)
def font(size, bold):
    for face in (
        ("arialbd.ttf", "DejaVuSans-Bold.ttf")
        if bold
        else ("arial.ttf", "DejaVuSans.ttf")
    ):
        try:
            return ImageFont.truetype(face, size)
        except OSError:
            pass
    raise OSError("Provide Arial or DejaVu Sans")


def label(d, x, y, s, n, b=False, c=ink, stroke=0):
    d.text(
        (x, y),
        s,
        fill=c,
        font=font(n, b),
        stroke_width=stroke,
        stroke_fill=navy,
        anchor="lt",
    )


def dot(d, p, r, fill, outline=ink, w=2):
    x, y = p
    d.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=outline, width=w)


def terrain(z):
    return Image.fromarray(paint(z)[:, :, ::-1].copy())


def bar(d, x, y, px, m):
    d.rectangle((x - 9, y - 23, x + px + 12, y + 12), fill=navy)
    label(d, x, y - 18, str(m) + " m", 14, True, white)
    d.line([(x, y + 4), (x + px, y + 4)], white, 3)


def make(tiles, extra, folder, dest, fig):
    fig.mkdir(exist_ok=True, parents=True)
    z, mode, points = load(tiles, folder)
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        s, shore, P, cores, out = search(z, mode, points, Path(tmp))
    img = Image.new("RGB", (1380, 964), paper)
    d = ImageDraw.Draw(img)
    label(
        d,
        42,
        32,
        "SOUNDINGS    /    GIENS     +     WESTERN TOMBOLO                                        FIELD TEST     01",
        19,
        True,
    )
    label(d, 40, 76, "Where could the bowl have rested?", 48, True)
    label(
        d,
        43,
        145,
        "Twenty-seven patches fit the description. The original findspot is unknown.",
        25,
    )

    def cart(x, y):
        return 42 + round(x - 954600), 210 + round(6223450 - y)

    view = terrain(z[1350:2050, 100:900])
    pix = np.asarray(view).copy()
    pix[P[1350:2050, 100:900] > 0] = [255, 213, 94]
    img.paste(Image.fromarray(pix), (42, 210))
    for core in cores:
        epsg, name, _, _, x, y, *rest = core
        p = cart(x, y)
        dot(d, p, 7, {4230: "#ff806c", 4326: "#fcfcf8", 4275: "#baa8ff"}[epsg])
    for key in ["H01", "H02", "H03", "H12"]:
        r = next(b for b in records(dest / "hollows.csv") if b["patch"] == key)
        x, y = cart(float(r["sample_X"]), float(r["sample_Y"]))
        if key == "H12":
            dot(d, (x, y), 16, None, white, 3)
            d.line([(x + 12, y - 12), (x + 40, y - 38), (x + 67, y - 38)], navy, 3)
            label(d, x + 71, y - 47, key, 21, True, ochre, 3)
        else:
            label(d, x - 59, y - 8, key, 16, True, ochre, 2)
    x, y = cart(954717, 6222852)
    d.rectangle((x - 23, y - 23, x + 23, y + 23), outline=white, width=2)
    label(d, x + 33, y - 10, "Open bend", 19, True, white, 2)
    bar(d, 69, 881, 100, 100)
    label(d, 65, 235, "N", 18, True, white, 2)
    d.line([(71, 265), (71, 301)], white, 3)
    d.polygon([(64, 270), (78, 270), (71, 257)], white)
    label(d, 876, 218, "Reading the map", 27, True)
    for k, (title, color) in enumerate(
        [
            ("Sand hollows at about 5 m", ochre),
            ("Cores if ED50", "#ff806c"),
            ("Cores if WGS 84", white),
            ("Cores if NTF (Greenwich)", "#baa8ff"),
        ]
    ):
        dot(d, (889, 281 + 40 * k), 8, color)
        label(d, 911, 271 + 40 * k, title, 21)
    label(d, 877, 437, "One set of three cores, plotted three ways.", 21)
    label(d, 877, 468, "None was identified as the recovery point.", 21)
    d.rectangle((866, 520, 1340, 908), navy)
    label(d, 890, 550, "H12   /   A depth check", 27, True, ochre)
    label(d, 890, 611, "4.6 m", 43, True, white)
    label(d, 890, 670, "1990–92 sounding below chart datum", 20, False, white)
    label(d, 890, 732, "4.97 m", 43, True, white)
    label(d, 890, 792, "2007 laser median below IGN69", 20, False, white)
    label(
        d, 890, 838, "Seven returns within 4 m. Different height", 19, False, "#b0d9da"
    )
    label(d, 890, 865, "references prevent a direct comparison.", 19, False, "#b0d9da")
    label(
        d,
        43,
        928,
        "Shom / IGN Litto3D PACA 2015    •    Shom historical soundings    •    OFB, Rade d’Hyères    •    Long & Vella, fig. 37    •    Lambert-93",
        17,
    )
    img.save(fig / "giens.png", optimize=True)
    img = Image.new("RGB", (1380, 729), paper)
    d = ImageDraw.Draw(img)
    label(
        d,
        40,
        31,
        "SOUNDINGS    /    GEOMETRY CHECKS                                                       FIELD TEST     02",
        19,
        True,
    )
    label(d, 38, 76, "Do the ridges meet?", 47, True)
    axes = {
        r["id"]: r
        for data in [dest / "crests.csv", dest / "new/ridges.csv"]
        for r in records(data)
    }
    for index, (title, note, x, y, ids) in enumerate(
        [
            (
                "Giens    /    H12",
                "Closest crest lies 40 m away",
                955114,
                6223026,
                ["G030"],
            ),
            (
                "Giens    /    Offshore",
                "6.56 m between fitted ends",
                954717,
                6222852,
                ["G002", "G012"],
            ),
            (
                "Western Var    /    Offshore",
                "4.75 m between fitted ends",
                928134,
                6226730,
                ["0928_6227-20150529-009", "0928_6227-20150529-064"],
            ),
        ]
    ):
        left = 40 + index * 440
        label(d, left, 159, title, 25, True)
        panel = terrain(mosaic(tiles if index < 2 else extra, x - 52, y + 52, 104, 104))
        img.paste(panel.resize((416, 416), Image.Resampling.BICUBIC), (left, 205))
        for k in ids:
            ends = [
                (left + 208 + 4 * (a - x), 413 - 4 * (b - y))
                for a, b in endpoints(axes[k])
            ]
            d.line(ends, navy, 6)
            d.line(ends, ochre, 3)
            for p in ends:
                dot(d, p, 5, ochre, navy)
        if index == 0:
            dot(d, (left + 288, 453), 11, None, white, 3)
            label(d, left + 306, 446, "H12", 18, True, white, 2)
        bar(d, left + 19, 595, 80, 20)
        label(d, left, 642, note, 23, True)
    label(
        d,
        40,
        697,
        "North up    •    Same scale    •    Yellow lines show fitted crests    •    Shom / IGN Litto3D PACA 2015, 1 m grid    •    Shading emphasizes relief",
        17,
    )
    img.save(fig / "ridges.png", optimize=True)


if __name__ == "__main__":
    make(*map(Path, sys.argv[1:]))
