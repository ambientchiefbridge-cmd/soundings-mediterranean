"""Publish paired images, dynamic sections, annotated cases and optional offline viewer."""

from check import d, rows, root, photos, pod
from pathlib import Path
import numpy as np, cv2 as cv, sys
import json, base64
from scipy.ndimage import map_coordinates

descriptions = [
    (
        "sel8",
        "Cala della Chiesa · Lavezzu",
        "A ridge in a narrow inlet. Two groups of laser returns place the centre higher than both flanks. Earlier habitat mapping puts 24 of 41 centre samples on rocky bottom with algae, 12 on sand and five on seagrass. The Late Neolithic occupation nearby cannot date this ridge.",
    ),
    (
        "sel0",
        "Southwest Corsica · 1198",
        "This segment drops more steeply on one side. All 41 centre samples lie within mapped seagrass. Compare the 2018 laser passes in the data table.",
    ),
    (
        "sel2",
        "Southeast Corsica · 1230",
        "A chain of uneven rises runs along the edge of an open patch. A 2016 interpretation places all centre samples on seagrass.",
    ),
    (
        "sel12",
        "Southeast Corsica · 1231",
        "A narrow rise near the edge of a survey tile. Both shallow and deep laser channels register a higher centre. All 41 central positions fall on mapped seagrass.",
    ),
    (
        "corner6",
        "Biguglia coast · The bend",
        "Two short fits meet at almost a right angle. The habitat map puts all 41 centre samples on seagrass and all 41 at +4 m on sand. That map uses laser corrections and may share evidence with the terrain model.",
    ),
    (
        "pass20",
        "Biguglia coast · The arc",
        "The highest scoring segment continues into a much larger arc. The seagrass map includes all centre positions and gives way to sand on one side. The map itself used laser corrections.",
    ),
    (
        "corner10",
        "West of Bonifacio · 1212",
        "Two fits make a corner amid irregular bottom relief. The older habitat map places all the sampled centre positions in seagrass.",
    ),
    (
        "corner13",
        "Agriates coast · 1201",
        "Several lines share a direction. The chosen section crosses a local high inside mapped seagrass. A corner in a rock field is weak evidence of masonry.",
    ),
    (
        "sel17",
        "Southwest Corsica · 1205",
        "A relatively shallow fit. Forty of its 41 centre samples fall on mapped seagrass. Age and origin are unknown.",
    ),
    (
        "sel6",
        "Eastern plain · Northern arc",
        "The two laser channels show a steep side and a much flatter side. Habitat mapping indicates seagrass. The oldest photo request was blank.",
    ),
    (
        "sel3",
        "Eastern plain · Middle arc",
        "Two laser channels register an edge with an uneven profile. The bend continues beyond both ends of the straight fit. No separate habitat query was used for this mark.",
    ),
    (
        "sel9",
        "Eastern plain · Southern arc",
        "An example of an extremely short straight segment along a much broader curve. It shares a laser tile with the middle arc. No separate habitat query was used for this mark.",
    ),
]


def plate(tag, r):
    z = np.load(d / (tag + ".npy"), allow_pickle=False).astype(float) / 100
    y, x = np.mgrid[0:720, 0:720]
    mid = np.array([float(r[k]) for k in ["col", "row"]])
    dx, dy = mid - np.rint(mid)

    # Draw the same central 180 m as in the 360 m IGN photo, facing grid north.
    def at(y, x):
        a = map_coordinates(z, [y + 90 + dy, x + 90 + dx], order=1, cval=-327.68)
        w = map_coordinates(
            (z > -100).astype(float), [y + 90 + dy, x + 90 + dx], order=1, cval=0
        )
        return np.where(w > 0.999, a, np.nan)

    m = at((y - 359.5) / 4, (x - 359.5) / 4)
    g, h = np.gradient(m, 0.25)
    shadow = np.clip(
        (0.78 + 0.68 * g - 0.46 * h) / np.sqrt(1 + g * g + h * h), -0.4, 1.15
    )
    palette = np.array(
        [
            [16, 44, 69],
            [21, 96, 125],
            [35, 139, 150],
            [99, 192, 177],
            [199, 224, 191],
            [234, 224, 179],
            [191, 161, 112],
            [157, 125, 87],
        ]
    )
    heights = [-22, -14, -9, -5, -1, 0, 3, 9]
    img = np.stack([np.interp(m, heights, v) for v in palette.T], -1) * (
        0.52 + shadow[:, :, None] * 0.62
    )
    img[~np.isfinite(shadow)] = [16, 32, 42]
    cv.imwrite(
        str(photos / (tag + ".jpg")),
        np.clip(img[:, :, ::-1], 0, 255).astype("uint8"),
        [cv.IMWRITE_JPEG_QUALITY, 95],
    )
    t = np.radians(float(r["angle"]))
    length = float(r["length"])
    along = np.linspace(-0.45, 0.45, 21)[:, None] * length
    offset = np.arange(-18, 19)[None, :]
    sections = at(
        -along * np.sin(t) - offset * np.cos(t), along * np.cos(t) - offset * np.sin(t)
    )
    return [[None if np.isnan(v) else round(float(v), 2) for v in a] for a in sections]


def build(dest=None):
    def img(name):
        if not dest:
            return name
        f = root / "docs" / name
        return (
            "data:image/"
            + ("png" if f.suffix == ".png" else "jpeg")
            + ";base64,"
            + base64.b64encode(f.read_bytes()).decode()
        )

    f = {r["id"]: r for r in rows("ridges")}
    views = []
    for tag, title, note in descriptions:
        ph = [p for p in rows("photos") if p["tag"] == tag and not int(p["blank"])]
        r = f[ph[0]["id"]]
        sections = plate(tag, r)
        layers = {
            dict(now="Current mosaic", mid="1980–95", old="1950–65")[v["layer"]]: img(
                "relief/"
                + tag
                + "_"
                + v["layer"]
                + (".jpg" if v["layer"] == "now" else ".png")
            )
            for v in ph
        }
        views.append(
            dict(
                title=title,
                note=note,
                id=r["id"],
                length=float(r["length"]),
                angle=float(r["angle"]),
                level=float(r["z"]),
                height=float(r["prominence"]),
                sections=sections,
                photos=layers,
                terrain=img("relief/" + tag + ".jpg"),
                passes=[q for q in rows("passes") if q["id"] == r["id"]],
            )
        )
    # The county plan and older DGU photo are public. Only show distances to the HHI boundary.
    line, fields = pod()

    def project(p):
        return [
            [round((x - 321980.71) / 420, 6), round((4949095.7 - y) / 420, 6)]
            for x, y in p.coords
        ]

    poddata = dict(
        image=img("crossings/Q063-L02_2011.jpg"),
        line=project(line),
        plan=[project(v.exterior) for v in fields],
    )
    template = Path(__file__).with_name("template.html").read_text(encoding="utf8")
    target = Path(dest) if dest else root / "docs/relief.html"
    target.write_bytes(
        template.replace(
            "/*DATA*/null", json.dumps(views, ensure_ascii=False, separators=(",", ":"))
        )
        .replace("/*POD*/null", json.dumps(poddata))
        .encode("utf8")
    )


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
