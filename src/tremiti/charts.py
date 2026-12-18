"""Two idealized scenarios using the open bathymetric raster."""

import numpy as np
from PIL import Image

from ..furno.shelf import load
from ..tides import charts as c
from .sea import indices, islands


def plot(folder, dest):
    p = folder / "gargano.nc"
    z = load(p)[2]
    a = np.nan_to_num(z, nan=0.0)
    seeds = indices(p)
    c.init(
        "SOUNDINGS     /     CENTRAL ADRIATIC                                      ICE AGE LANDSCAPES",
        "When would the islands join Gargano?",
        "Two sea levels on the modern seabed. Pianosa joins the mainland at 101 m in this model. The actual date is unknown.",
    )
    colors = [(32, 80, 99), (111, 188, 175), (234, 166, 100), (232, 222, 195)]
    for left, level in [(56, 98), (738, 120)]:
        lab = islands(a, level)
        connected = lab == lab[seeds["Gargano"]]
        idx = np.where(
            ~np.isfinite(z) | (z >= 0), 3, np.where(connected, 1, np.where(lab, 2, 0))
        )
        rgb = np.array(colors, dtype="uint8")[idx[::-1]]
        w, h, top = 643, 598, 214
        panel = Image.fromarray(rgb).resize((w, h), Image.Resampling.LANCZOS)
        c.im.paste(panel, (left, top))
        c.label(left, 174, f"{level} m lower", 25, c.ink, True)
        c.label(
            left + w,
            178,
            ("Pianosa offshore" if level == 98 else "Pianosa connected"),
            20,
            c.teal,
            True,
            anchor="ra",
        )
        for k, (i, j) in seeds.items():
            x = round(left + (j + 0.5) * w / z.shape[1])
            y = round(top + (z.shape[0] - 0.5 - i) * h / z.shape[0])
            c.g.ellipse(
                (x - 6, y - 6, x + 6, y + 6), fill=c.ink, outline="white", width=2
            )
            text = "Palagruža" if k == "Palagruza" else k
            span = {"Pianosa": 90, "Palagruza": 106, "Gargano": 95, "San Domino": 124}[
                k
            ]
            c.g.rounded_rectangle(
                (x + 10, y - 14, x + 10 + span, y + 14), radius=4, fill=c.bg
            )
            c.label(x + 16, y - 11, text, 18, c.ink, True)
        c.g.rounded_rectangle(
            (left + w - 145, top + h - 60, left + w - 14, top + h - 14),
            radius=4,
            fill=c.ink,
        )
        c.g.line(
            (left + w - 128, top + h - 26, left + w - 31, top + h - 26),
            fill="white",
            width=4,
        )
        c.label(left + w - 80, top + h - 54, "~20 km", 16, "white", True, anchor="ma")
    for x, i, s in [
        (56, 3, "Land / missing depths"),
        (351, 1, "Shelf linked to Gargano"),
        (677, 2, "Detached shelf"),
        (921, 0, "Water"),
    ]:
        c.g.rectangle((x, 837, x + 26, 854), fill=colors[i])
        c.label(x + 38, 833, s, 19, c.ink, True)
    c.label(1381, 834, "North up   /   41.38–42.50° N", 18, c.muted, False, "ra")
    c.label(
        55,
        875,
        "EMODnet Bathymetry Consortium · DTM 2024 · EU · CC BY 4.0     /     Model by Soundings     /     No dates or archaeological finds inferred",
        17,
        c.muted,
    )
    dest.mkdir(exist_ok=True, parents=True)
    c.im.save(dest / "crossings.png")
