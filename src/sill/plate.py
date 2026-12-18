"""Label proposed segments on 2023 orthophoto crops."""

import math
import sys
from pathlib import Path

import cv2 as cv
from PIL import Image

from ..shoals.plate import bar, dot, yellow
from ..survey_tables import rows
from ..tides import charts as c
from .plan import root
from .run import bundled, read


def panel(k, x, y, w, h, cx, cy, span):
    im = cv.imread(str(bundled(k + "-2023.jpg")))
    crop = cv.getRectSubPix(
        im, (round(4 * span), round(4 * span * h / w)), (799.5 + 4 * cx, 799.5 - 4 * cy)
    )
    c.im.paste(
        Image.fromarray(
            cv.cvtColor(
                cv.resize(crop, (w, h), interpolation=cv.INTER_CUBIC), cv.COLOR_BGR2RGB
            )
        ),
        (x, y),
    )
    return lambda e, n: (
        x + w / 2 + w * (e - cx) / span,
        y + h / 2 - w * (n - cy) / span,
    )


def edge(k, mode="land", rank=1):
    r = next(
        q
        for q in read("edges")
        if q["id"] == k
        and q["role"] == "head"
        and q["mode"] == mode
        and int(q["rank"]) == rank
    )
    return [float(r[key]) for key in ("east", "north", "angle")]


def mark(at, e, n, t):
    a = math.radians(t)
    for u in (-3, 3):
        dot(at(e + u * math.cos(a), n + u * math.sin(a)), yellow, 4)


def save(dst, name):
    c.label(
        55,
        856,
        "North up    /    IDEIB 2023    /    Institut Cartogràfic i Geogràfic de les Illes Balears    /    Cropped and annotated    /    See NOTICE.md",
        17,
        c.muted,
    )
    c.im.save(dst / name, quality=94, subsampling=0)


def known(dst):
    c.init(
        "SOUNDINGS    /    MENORCA + MALLORCA                                      DETECTOR CHECK",
        "Where the old search window fell",
        "Turquoise outlines show the old limits for line centres. Yellow dots bound each revised 6 m test. Lower panels show the same tests up close.",
    )
    heads = rows(root / "data/wake/heads.csv") + read("heads")
    for j, (k, label, desc) in enumerate(
        [
            ("M033", "Cap de Forma", "Rank 2   /   Western scarp"),
            ("M040", "Pop Mosquer", "Rank 1   /   Entrance area"),
            ("Morell", "Cala Morell", "Rank 1   /   House side"),
            ("A025", "Sa Ferradura", "Rank 1   /   Near museum point"),
        ]
    ):
        x = 55 + j * 336
        c.label(x, 177, label, 22, c.teal, True)
        e, n, t = edge(k, rank=2 if k == "M033" else 1)
        at = panel(k, x, 218, 316, 316, 0, 0, 140)
        ang = math.radians(float(next(q for q in heads if q["id"] == k)["angle"]))
        co, si = math.cos(ang), math.sin(ang)
        path = [
            at(u * co - v * si, u * si + v * co)
            for u, v in [(-15, -6), (15, -6), (15, 6), (-15, 6), (-15, -6)]
        ]
        c.g.line(path, fill=c.ink, width=5)
        c.g.line(path, fill="#58f9da", width=2)
        mark(at, e, n, t)
        bar(x + 16, 511, 316 * 20 / 140, 20)
        at = panel(k, x, 549, 316, 208, e, n, 36)
        mark(at, e, n, t)
        c.label(x, 779, desc, 18, c.ink, True)
    c.label(
        55,
        815,
        "The museum and municipal points for Sa Ferradura differ by 33 m. Proximity alone cannot identify the wall.",
        19,
        c.muted,
    )
    save(dst, "controls.jpg")


def cases(dst):
    c.init(
        "SOUNDINGS    /    COASTAL FOLLOW-UP                                      MALLORCA + IBIZA",
        "Four lines with different explanations",
        "The two broad patterns above emerged during visual review. Yellow dots below mark the detector’s top local land or water edge.",
    )
    for i, (k, title, span, e, n, note) in enumerate(
        [
            (
                "A073",
                "Caló des Màrmols",
                165,
                0,
                7,
                "The dark zigzag changes shape between flights.",
            ),
            (
                "B018",
                "Canal d’en Martí",
                154,
                3,
                28,
                "Geologists document eroded igneous dykes here.",
            ),
            (
                "C039",
                "Punta Negra",
                108,
                -28,
                0,
                "A quarry and boat shelters are recorded on this point.",
            ),
            (
                "B040",
                "Platges de Comte",
                88,
                -21,
                51,
                "All seven sample points fall on mapped rocky outcrop.",
            ),
        ]
    ):
        x = 55 + i % 2 * 680
        y = 178 + i // 2 * 334
        c.label(x, y, k + "    /    " + title, 21, c.teal, True)
        at = panel(k, x, y + 34, 648, 236, e, n, span)
        if i >= 2:
            mark(at, *edge(k, mode="land" if i == 2 else "sea"))
        bar(x + 18, y + 246, 648 * 10 / span, 10)
        c.label(x, y + 282, note, 19, c.ink, True)
    save(dst, "cases.jpg")


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    dest.mkdir(exist_ok=True, parents=True)
    known(dest)
    cases(dest)
