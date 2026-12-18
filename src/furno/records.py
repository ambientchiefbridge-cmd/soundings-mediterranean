"""Source checks on cave notes, sonar coverage and the Scalo di Furno locator."""

import io
import json
import logging
import re
import zipfile

import cv2 as cv
import numpy as np
import pypdf
import shapefile
from shapely.geometry import Point, shape

from ..brink.register import features
from ..survey_tables import rows, save
from .plan import tiles
from .shelf import to
from .troughs import field, score

old = r"paleolit|palaeolit|preistor|selc[ei]|litic|pleist|fossil|neander|musterian|eoliti|preist|paleont|manufatt|cocci|ceramic|archeol|repert|bronzo|ossa\b|ossee"
wet = r"mare\b|sommer|subacqu|immers|marina|sottomar|litoral|costa\b|spiaggia|sifone|semisomm"


def notes(folder):
    fs = json.loads((folder / "speleo.json").read_bytes())["features"]
    out = []
    for f in fs:
        p = f["properties"]
        t = " ".join(
            str(p.get(k, "") or "")
            for k in [
                "info_modal",
                "note_grott",
                "utilizzo",
                "nome",
                "localita",
                "toponimo_l",
            ]
        )
        out.append(
            [
                p["codice"],
                p["data ultim"],
                int(bool(re.search(old, t, re.IGNORECASE))),
                int(bool(re.search(wet, t, re.IGNORECASE))),
            ]
        )
    save(folder / "lexicon.csv", ["pu", "updated", "past", "water"], out)


def match(folder):
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    page = pypdf.PdfReader(folder / "early.pdf").get_object(120)
    a = 255 - cv.imdecode(np.frombuffer(page.get_data(), np.uint8), 0)
    b = cv.resize(
        cv.imread(str(folder / "2006.jpg"), 0),
        (1500, 1500),
        interpolation=cv.INTER_AREA,
    )
    u, x = features(a)
    v, y = features(b)
    pairs = cv.BFMatcher().knnMatch(x, y, k=2)
    q = np.array(
        [(i.queryIdx, i.trainIdx) for i, j in pairs if i.distance < 0.75 * j.distance]
    )
    r, s = u[q[:, 0]], v[q[:, 1]]
    train = r[:, 0] < 1000
    mat, ok = cv.estimateAffinePartial2D(r[train], s[train], ransacReprojThreshold=4.0)

    def predict(t):
        return (t @ mat[:, :2].T + mat[:, 2] + 0.5) * [1.2, -1.2] + [743700, 4462800]

    dist = np.linalg.norm(
        predict(r[~train]) - ((s[~train] + 0.5) * [1.2, -1.2] + [743700, 4462800]),
        axis=1,
    )
    four, six = predict(np.array([[1145, 429], [1244, 489]]))
    place = to.transform(17.874066, 40.275725)
    assert "40.275725" in pypdf.PdfReader(folder / "county.pdf").pages[3].extract_text()
    save(
        folder / "locator.csv",
        [
            "fit",
            "inliers",
            "held",
            "p50_m",
            "p90_m",
            "label4_E",
            "label4_N",
            "label6_E",
            "label6_N",
            "picciolo_E",
            "picciolo_N",
            "gap_m",
        ],
        [
            [
                train.sum(),
                ok.sum(),
                len(dist),
                *np.percentile(dist, [50, 90]).round(2),
                *four.round(1),
                *six.round(1),
                *np.round(place, 1),
                round(np.linalg.norm(place - six)),
            ]
        ],
    )
    return six


def contours(folder):
    with zipfile.ZipFile(folder / "vectors.zip") as z:

        def read(ext):
            return io.BytesIO(
                z.read(next(k for k in z.namelist() if k.endswith("." + ext)))
            )

        r = shapefile.Reader(**{ext: read(ext) for ext in ("shp", "shx", "dbf")})
        return [(s.record["CONTOUR"], shape(s.shape)) for s in r.iterShapeRecords()]


def survey(folder, six):
    curves = contours(folder)
    a = cv.imread(str(folder / "port.png"))
    out = []
    for level in sorted({k for k, _ in curves}):
        lines = [g for k, g in curves if k == level]
        xy = np.vstack(
            [
                np.asarray(g.coords)
                for geom in lines
                for g in (geom.geoms if hasattr(geom, "geoms") else [geom])
            ]
        )
        X, Y = np.int32((xy - [745100, 4461300]) / [4, -4]).T
        vals = a[Y, X, 1]
        out.append(
            [
                level,
                len(lines),
                len(xy),
                *np.percentile(vals, [10, 50, 90]).round(2),
                round(min(g.distance(Point(six)) for g in lines), 1),
            ]
        )
    save(
        folder / "sonar.csv",
        ["z_m", "curves", "vertices", "green10", "green50", "green90", "label6_gap_m"],
        out,
    )
    peaks = [
        (r["id"], r["rank"])
        for r in rows(folder / "checks.csv")
        if r["id"][0] in "WIA" and int(r["pass"])
    ]
    targets = [r for r in rows(folder / "tests.csv") if (r["id"], r["rank"]) in peaks]
    out = []
    for i, (x, y) in enumerate(tiles, 1):
        img, _ = field(cv.imread(str(folder / f"t{i}.png")), True)
        for p in targets:
            e, n = float(p["x"]), float(p["y"])
            u, v = int((e - x) // 4), int((y + 8000 - n) // 4)
            if min(u, v, 1999 - u, 1999 - v) < 12:
                continue
            vals = [float(score(img, u, v, int(p["bearing"]), w)) for w in [4, 7]]
            out.append(
                [
                    p["id"],
                    p["rank"],
                    p["shift"],
                    i,
                    *[round(q, 3) if np.isfinite(q) else "" for q in vals],
                    round(min(g.distance(Point(e, n)) for _, g in curves), 1)
                    if p["shift"] == "0"
                    else "",
                ]
            )
    save(
        folder / "overlap.csv",
        ["id", "rank", "shift", "tile", "score16", "score28", "nearest_contour_m"],
        out,
    )
