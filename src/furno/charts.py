"""Shelf visualization from the bundled EMODnet products."""

import numpy as np
from PIL import Image

from ..survey_tables import rows
from ..tides import charts as c
from .shelf import load, ocean


def plot(folder, dest):
    dest.mkdir(exist_ok=True, parents=True)
    c.init(
        "SOUNDINGS    /    PUGLIA                                      LATE PLEISTOCENE     •     LEVEL SCENARIO",
        "How far was the water from the caves?",
        "At a sea level 120 m lower, much of the seabed off Uluzzo could have been an inland plain.",
    )
    x, y, z, *_ = load(folder / "shelf.nc")
    deep = ocean(z, 120)
    # Display extent cropped after connectivity testing.
    a = np.zeros((*z.shape, 3), dtype="uint8")
    a[:] = [215, 223, 211]
    mask = np.isfinite(z)
    a[mask] = [225, 187, 118]
    a[deep] = [25, 78, 96]
    a[ocean(z, 130)] = [17, 62, 80]
    a[(~deep) & ocean(z, 110)] = [188, 144, 80]
    sl = np.s_[60:1020, 215:885]
    l, t, w, h = 55, 197, 514, 634
    c.im.paste(
        Image.fromarray(a[sl][::-1]).resize((w, h), Image.Resampling.NEAREST), (l, t)
    )
    for e, n, label, side in [
        (742197, 4507885, "Torre Testa", -1),
        (752150, 4449191, "Cavallo", -1),
        (736700, 4510900, "Guaceto", -1),
    ]:
        i, j = np.unravel_index(np.argmin((x - e) ** 2 + (y - n) ** 2), x.shape)
        px = l + round(w * (j - 215) / 670)
        py = t + h - round(h * (i - 60) / 960)
        c.g.ellipse(
            (px - 6, py - 6, px + 6, py + 6), fill=c.rust, outline="white", width=2
        )
        c.label(
            px + side * 12,
            py + (-10 if label != "Torre Testa" else 0),
            label,
            17,
            c.ink,
            True,
            "ra",
        )
    c.label(l + 18, t + 40, "N ↑", 18, c.ink, True)
    for i, (title, color) in enumerate(
        [
            ("Mainland / no depth", "#d7dfd3"),
            ("Exposed shelf", "#e1bb76"),
            ("Sea", "#194e60"),
        ]
    ):
        xx = [608, 873, 1090][i]
        c.g.rectangle((xx, 204, xx + 22, 226), fill=color)
        c.label(xx + 34, 204, title, 19, c.ink)
    c.label(608, 270, "Nearest connected sea   /   km", 24, c.ink, True)
    c.label(609, 316, "Reference area", 17, c.muted, True)
    for i, v in enumerate([60, 110, 120, 130]):
        c.label(
            952 + 124 * i,
            316,
            f"−{v} m",
            17,
            c.teal if v == 120 else c.muted,
            True,
            "ra",
        )
    q = {(r["pu"], int(r["level"])): r for r in rows(folder / "levels.csv")}
    for j, (key, title) in enumerate(
        [
            ("520", "Cavallo"),
            ("994", "Corvine"),
            ("Testa", "Torre Testa"),
            ("Guaceto", "Guaceto"),
            ("106", "Romanelli"),
            ("329", "Delle Mura"),
            ("525", "Cipolliane"),
            ("117", "Del Diavolo"),
        ]
    ):
        yy = 358 + j * 43
        c.g.line((609, yy - 8, 1340, yy - 8), fill=c.gray)
        c.label(609, yy, title, 20)
        for i, v in enumerate([60, 110, 120, 130]):
            r = q[key, v]
            s = f"{int(r['distance_m']) / 1000:.1f}" + ("*" if r["flag"] != "0" else "")
            c.label(
                952 + 124 * i, yy, s, 20, c.teal if v == 120 else c.ink, v == 120, "ra"
            )
    c.label(
        609,
        724,
        "*  Interpolated or missing interpolation status at nearest cell.",
        18,
        c.muted,
    )
    c.label(
        609,
        760,
        "Modern depths, with no adjustment for erosion or land motion.",
        18,
        c.muted,
    )
    c.label(
        609,
        796,
        "The map shows the central sector. The table extends beyond it.",
        18,
        c.muted,
    )
    c.label(
        55,
        859,
        "EMODnet Bathymetry Consortium, DTM 2024  •  EU, CC BY 4.0  •  Subset and sea-level scenarios by Soundings. For research only.",
        17,
        c.muted,
    )
    c.im.save(dest / "shelf.png")
