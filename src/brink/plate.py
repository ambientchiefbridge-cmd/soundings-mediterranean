"""Publish only credited DLS crops. No pixels from the survey paper or 2019."""

import sys
from pathlib import Path

import cv2 as cv
from PIL import Image

from ..shoals.plate import bar, dot, yellow
from ..tides import charts as c
from .run import fig, read


def crop(folder, file, x, y, w, h, e, n, span, scale):
    im = cv.imread(str(folder / file))
    px = len(im) / scale
    patch = cv.getRectSubPix(
        im,
        (round(span * px), round(span * h / w * px)),
        (e * px - 0.5, (scale - n) * px - 0.5),
    )
    small = cv.resize(
        patch, (w, h), interpolation=cv.INTER_AREA if span * px > w else cv.INTER_CUBIC
    )
    c.im.paste(Image.fromarray(cv.cvtColor(small, cv.COLOR_BGR2RGB)), (x, y))
    return lambda a, b: (x + w / 2 + (a - e) * w / span, y + h / 2 - (b - n) * w / span)


def finish(dst, name, years):
    c.label(
        55,
        858,
        "North up    /    "
        + years
        + "    /    © Republic of Cyprus, Department of Lands and Surveys    /    CC BY 4.0    /    Cropped and annotated",
        17,
        c.muted,
    )
    c.im.save(dst / name, quality=94, subsampling=0)


def nissia(folder, dst):
    c.init(
        "SOUNDINGS     /     CYPRUS                                         01     SURVEY EXTENT",
        "Where the divers counted pottery",
        "The orange box approximates the published survey extent. The strongest repeat in the wider water search falls well south of it.",
    )
    at = crop(folder, "link.jpg", 55, 203, 590, 602, 1020, 800, 980, 2000)
    rect = [
        at(float(r["east"]) - 596300, float(r["north"]) - 3872800)
        for r in read("bounds")
    ]
    for color, size in [(c.ink, 6), ("#ff9c56", 3)]:
        c.g.line(rect + [rect[0]], fill=color, width=size)
    point = at(1223.729, 481.487)
    dot(point, yellow, 7)

    def text(p, t, w):
        x, y = p
        c.g.rectangle((x, y, x + w, y + 29), fill=c.ink)
        c.label(x + 7, y + 5, t, 16, c.bg, True)

    text(at(1225, 945), "2016–17", 85)
    text((point[0] + 14, point[1] - 14), "E080 / 2", 81)
    text(at(590, 1150), "Neolithic site", 129)
    c.g.line([at(717, 1102), at(730, 1060)], fill=c.ink, width=3)
    dot(at(730, 1060), c.bg, 4)
    bar(83, 773, 60, 100)
    c.label(677, 199, "A second scan inside Nissia Coves", 25, c.teal, True)
    c.label(
        677, 240, "Five water picks in an extra 400 m square. Two are near symbols", 20
    )
    c.label(
        677, 268, "for pottery of mixed dates. The bowl’s find point is unresolved.", 20
    )
    a = crop(folder, "img/NCS.jpg", 677, 315, 340, 340, 185, 213, 247, 400)
    for r in read("inset")[:5]:
        x, y = a(float(r["east"]), float(r["north"]))
        dot((x, y), yellow, 5)
        c.g.rectangle([x + 7, y - 11, x + 23, y + 9], fill=c.ink)
        c.label(x + 15, y - 1, r["rank"], 15, c.bg, True, "mm")
    bar(697, 628, 55, 40)
    b = crop(folder, "axis-2014.jpg", 1041, 315, 340, 340, 82, 80, 68, 160)
    for r in read("inset")[1:4:2]:
        x, y = b(float(r["east"]) - 128, float(r["north"]) - 110)
        for u in [-1, 1]:
            dot((x + u * 20, y), yellow, 4)
    bar(1061, 628, 50, 10)
    c.label(677, 673, "Five ranked positions", 18, c.muted, True)
    c.label(1041, 673, "Detail of positions 2 and 4", 18, c.muted, True)
    c.label(677, 725, "2 of 5 picks", 27, c.teal, True)
    c.label(1041, 725, "15 of 23 shifts", 27, c.teal, True)
    c.label(
        677,
        770,
        "Within 5 m of a pottery symbol. Map alignment errors can exceed 5 m.",
        19,
    )
    finish(
        dst,
        "coves.jpg",
        "DLS 2014   •   Survey extent after Ausiayevich (2019), fig. 9",
    )


def cases(folder, dst):
    c.init(
        "SOUNDINGS     /     CYPRUS                                         02     FOUR PHOTO CHECKS",
        "What survived the comparison",
        "The same ground in three aerial surveys. Dark bands recur in the cove. On the cliff, one apparent corner is part of a larger fracture system.",
    )
    for j, (key, title, note, span) in enumerate(
        [
            ("context", "Paralimni–Nissia", "Known dig missed in top five", 114),
            ("axis", "Nissia Coves", "Bend in the eastern channel", 120),
            ("E072", "Cape Greco coast", "Best shore repeat", 64),
            ("E080", "South of the survey", "Best water repeat", 112),
        ]
    ):
        x = 55 + j * 336
        c.label(x, 184, title, 21, c.teal, True)
        c.label(x, 215, note, 17, c.muted)
        for i, y in enumerate([1963, 1993, 2014]):
            top = 256 + i * 192
            if key == "context":
                fname = "img/E075.jpg" if y == 2014 else f"context-{y}.jpg"
                e, n, s = 230, 260, 400
            elif key == "axis":
                fname = f"axis-{y}.jpg"
                e, n, s = 82, 80, 160
            elif y == 1963:
                fname = f"img/{key}-1963.jpg"
                r = next(r for r in read("detail") if r["file"] == key + "-2014.jpg")
                q = next(r for r in read("grid") if r["id"] == key)
                e, n, s = (
                    int(r["x"]) - int(q["x"]) + 100,
                    int(r["y"]) - int(q["y"]) + 100,
                    400,
                )
            else:
                fname = f"{key}-{y}.jpg"
                e, n, s = 100, 100, 200
            at = crop(folder, fname, x, top, 316, 180, e, n, span, s)
            if key in ("E080", "E072"):
                for dt in [-6, 6]:
                    dot(at(e + dt, n), yellow, 3)
            c.g.rectangle([x, top, x + 61, top + 25], fill=c.ink)
            c.label(x + 6, top + 5, str(y), 16, c.bg, True)
            if i == 2:
                bar(x + 19, top + 155, round(316 * 20 / span), 20)
    finish(dst, "checks.jpg", "DLS 1963, 1993 and 2014")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else fig
    dst.mkdir(exist_ok=True, parents=True)
    nissia(folder, dst)
    cases(folder, dst)
