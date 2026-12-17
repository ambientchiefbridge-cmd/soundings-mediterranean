"""Render the two comparisons from bundled orthophoto exports."""

import math
import sys
from pathlib import Path

import cv2 as cv
from PIL import Image

from ..shoals.plate import bar, dot, yellow
from ..spans.testbed import coordinates
from ..survey_tables import rows
from ..tides import charts as c
from .plan import data, root


def panel(path, cx, cy, width, height, left, top, w, h):
    im = cv.imread(str(path))
    crop = cv.getRectSubPix(im, (round(width), round(height)), (cx - 0.5, cy - 0.5))
    result = cv.resize(crop, (w, h), interpolation=cv.INTER_CUBIC)
    c.im.paste(Image.fromarray(cv.cvtColor(result, cv.COLOR_BGR2RGB)), (left, top))


def artina(dst):
    c.init(
        "SOUNDINGS     /     CROATIA                                       ARTINA     +     VRGADA",
        "Which patch did the swimmer cross?",
        "The dots mark the 48 m strip. Croatia’s habitat map places a seagrass symbol at the upper end, circled on the right.",
    )
    r = next(q for q in rows(root / "data/spans/routes.csv") if q["id"] == "J041")
    for left, year, cx, cy, t in [
        (55, "2014-2016", 419597, 4858603, 2),
        (737, "2024", 419885, 4858315, 1 / 0.3),
    ]:
        path = root / "figures/spans" / f"J041-{year}.jpg"
        mid = Image.open(path).width / 2
        c.label(left, 192, year.replace("-", "–") + "     /     DGU", 22, c.teal, True)
        panel(
            path,
            (419658 - cx) * t + mid,
            (cy - 4858450) * t + mid,
            204 * t,
            162 * t,
            left,
            234,
            645,
            512,
        )
        for along, across in [(60, -66), (108, -60)]:
            x, y = coordinates(r, along, across)
            px = left + 645 * (0.5 + (x - 419658) / 204)
            py = 234 + 512 * (0.5 + (4858450 - y) / 162)
            dot((px, py), yellow, 6)
            if year == "2024" and along == 60:
                c.g.ellipse(
                    (px - 20, py - 20, px + 20, py + 20), outline="#73f5db", width=3
                )
        bar(left + 25, 712, 645 * 30 / 204, 30)
    c.label(
        55,
        778,
        "The 2016 film shows submerged leaves and pale gaps. The available views cannot fix the swimmer on the marked strip.",
        21,
        c.ink,
        True,
    )
    c.label(
        55,
        836,
        "North up    /    Državna geodetska uprava, Croatia    /    Otvorena dozvola    /    Bioportal 2023, indirect mapping    /    See NOTICE.md",
        18,
        c.muted,
    )
    c.im.save(dst / "swim.jpg", quality=94, subsampling=0)


def menorca(dst):
    c.init(
        "SOUNDINGS     /     MENORCA                                       2023     ORTHOPHOTOS",
        "What a persistent line can miss",
        "Yellow dots bound each 16 m test. Counts show how many of the same 17 points retained contrast as more dates were added.",
    )
    scores = rows(data / "scores.csv")
    extra = rows(data / "extra.csv")
    for left, k, role, name, note in [
        (55, "M033", "neck", "Cap de Forma", "Known site nearby"),
        (508, "M050", "shallow", "Shallow water", "Mapped rock with algae"),
        (961, "M053", "cap", "Land comparison", "Follows a visible track"),
    ]:
        q = next(r for r in scores if r["id"] == k and r["role"] == role)
        f = next(
            r for r in extra if r["id"] == k and r["role"] == role and r["shift"] == "0"
        )
        c.label(left, 202, k + "     /     " + name, 22, c.teal, True)
        scale = 422 / 106
        panel(
            root / "figures/wake" / f"{k}-2023.jpg",
            800 + 4 * float(q["east"]),
            800 - 4 * float(q["north"]),
            424,
            424,
            left,
            249,
            422,
            422,
        )
        t = math.radians(float(q["angle"]))
        for u in [-8, 8]:
            dot(
                (
                    left + 211 + u * math.cos(t) * scale,
                    249 + 211 - u * math.sin(t) * scale,
                ),
                yellow,
                5,
            )
        bar(left + 22, 641, scale * 20, 20)
        c.label(left, 697, note, 22, c.ink, True)
        c.label(
            left,
            738,
            f"3 dates    {f['initial']}/17       •       7 dates    {f['common']}/17",
            21,
            c.muted,
        )
    c.label(
        55,
        802,
        "A line can endure for decades without being ancient. The test also missed both known archaeological settings.",
        21,
        c.ink,
        True,
    )
    c.label(
        55,
        854,
        "North up    /    Institut Cartogràfic i Geogràfic de les Illes Balears    /    IDEIB 2023    /    Cropped and annotated    /    See NOTICE.md",
        17,
        c.muted,
    )
    c.im.save(dst / "menorca.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    dst = Path(sys.argv[1])
    dst.mkdir(parents=True, exist_ok=True)
    artina(dst)
    menorca(dst)
