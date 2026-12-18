"""Compare survey illustrations with the DLS mosaics. No sherd locations inferred."""

import hashlib

import cv2 as cv
import numpy as np
import requests
from shapely.geometry import Point, Polygon

from ..survey_tables import rows, save
from . import repeat, rooms

paper = (
    "https://honorfrostfoundation.org/wp-content/uploads/2019/10/Abstract_Magdalena.pdf"
)
digest = "66fd14077af9ea5dec3e339c69afa9175036d84c4869652703fcca7a3d00f0e9"


def features(a):
    k, x = cv.SIFT_create(contrastThreshold=0.025).detectAndCompute(a, None)
    return np.array([i.pt for i in k]), x


def fit(source, target, size, x0, y0, width, figure):
    u, x = features(source)
    v, y = features(cv.resize(target, (size, size), interpolation=cv.INTER_AREA))
    pairs = cv.BFMatcher().knnMatch(x, y, k=2)
    q = np.array(
        [(i.queryIdx, i.trainIdx) for i, j in pairs if i.distance < 0.7 * j.distance]
    )
    r, s = u[q[:, 0]], v[q[:, 1]]
    train = r[:, 1] < 750 if figure == 9 else r[:, 1] > 330
    mat, inlier = cv.estimateAffinePartial2D(
        r[train], s[train], ransacReprojThreshold=3.0
    )

    def xy(p):
        uv = p @ mat[:, :2].T + mat[:, 2] + 0.5
        return uv * [width / size, -width / size] + [x0, y0 + width]

    d = np.linalg.norm(
        xy(r[~train])
        - ((s[~train] + 0.5) * [width / size, -width / size] + [x0, y0 + width]),
        axis=1,
    )
    summary = [
        figure,
        len(q),
        train.sum(),
        int(inlier.sum()),
        len(d),
        *np.round(np.percentile(d, [50, 75, 90]), 2),
        int((d < 10).sum()),
        *np.round(mat.flatten(), 7),
    ]
    return xy, summary


def registration(folder, download):
    from pypdf import PdfReader

    p = folder / "Nissia.pdf"
    if not p.exists() and download:
        res = requests.get(paper, timeout=90)
        res.raise_for_status()
        if hashlib.sha256(res.content).hexdigest() != digest:
            raise ValueError("Thesis changed")
        p.write_bytes(res.content)
    if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected PDF")
    doc = PdfReader(p)

    def photo(obj, flag=1):
        return cv.imdecode(
            np.frombuffer(doc.get_object(obj).get_data(), np.uint8), flag
        )

    wide, w = fit(
        photo(41, 0),
        cv.imread(str(folder / "link.jpg"), 0),
        1300,
        596300,
        3872800,
        2000,
        9,
    )
    close, c = fit(
        photo(45, 0),
        cv.imread(str(folder / "img/NCS.jpg"), 0),
        900,
        597320,
        3873460,
        400,
        11,
    )
    save(
        folder / "fits.csv",
        [
            "figure",
            "matches",
            "train",
            "inliers",
            "held",
            "median_m",
            "q75_m",
            "q90_m",
            "under10",
            "a",
            "b",
            "tx",
            "c",
            "d",
            "ty",
        ],
        [w, c],
    )
    b, g, r = cv.split(photo(41).astype("int16"))
    components = cv.connectedComponentsWithStats(
        np.uint8((r > g + 22) & (r > b + 22) & (r > 104))
    )[2][1:]
    x, y, dx, dy, _ = components[np.argmax(components[:, 4])].tolist()
    bounds = wide(
        np.array([[x, y], [x + dx, y], [x + dx, y + dy], [x, y + dy]], float) - 0.5
    )
    rect = Polygon(bounds)
    save(folder / "bounds.csv", ["east", "north"], np.round(bounds, 2))
    origin = {r["id"]: [int(r["x"]), int(r["y"])] for r in rows(folder / "grid.csv")}

    def loc(r):
        return np.array([float(r["east"]), float(r["north"])])

    gaps = []
    for r in rows(folder / "marks.csv"):
        p = Point(loc(r) + origin[r["id"]])
        gaps.append([r["id"], r["zone"], r["rank"], round(p.distance(rect), 1)])
    save(folder / "gaps.csv", ["id", "zone", "rank", "gap_m"], gaps)
    ncs(folder, close, photo(45))


def ncs(folder, close, plot):
    k = "NCS"
    count, items = rooms.screen(folder, k)
    save(
        folder / "inset_counts.csv",
        ["id", "segments", "proposals", "sea", "land", "blue_px", "shore_px"],
        [count],
    )
    save(
        folder / "inset.csv",
        ["id", "zone", "rank", "east", "north", "angle", "size", "score"],
        items,
    )
    marks = rows(folder / "inset.csv")
    stats, _ = repeat.heldout(folder, k, marks)
    save(
        folder / "inset_repeat.csv",
        [
            "id",
            "zone",
            "rank",
            "covered",
            "n",
            "c1963",
            "c2019",
            "ge1963",
            "ge2019",
            "weaker",
        ],
        stats,
    )
    # White high-frequency print in the distribution panel. Dots can merge or be missed.
    gray = cv.cvtColor(plot, cv.COLOR_BGR2GRAY)
    contrast = gray.astype(np.int16) - cv.medianBlur(gray, 9)
    Y, X = np.indices(gray.shape)
    mask = (Y >= 86) & (Y < 355) & (X >= 298) & (X < 583) & (contrast > 50)
    wet = rooms.zones(cv.imread(str(folder / "img/NCS.jpg")))[0]
    out = []
    for cutoff in (95, 120, 150):
        y, x = np.nonzero(mask & (plot.min(axis=2) >= cutoff))
        printed = close(np.column_stack([x, y]))
        for r in marks[:5]:
            h = np.array(
                [
                    [
                        float(r["east"]) * 4 - 0.5,
                        1599.5 - float(r["north"]) * 4,
                        np.deg2rad(float(r["angle"])),
                        float(r["size"]),
                    ]
                ]
            )
            pts = repeat.offsets(h)[0]
            good = rooms.at(wet, rooms.mesh(pts))[:, :, :, 1].sum(2).min(1) >= 9
            for j, pt in enumerate(pts):
                p = (pt[:2] + 0.5) * [0.25, -0.25] + [597320, 3873860]
                d = np.linalg.norm(printed - p, axis=1)
                out.append(
                    [
                        r["rank"],
                        j,
                        int(good[j]),
                        cutoff,
                        len(x),
                        round(d.min(), 1),
                        int((d <= 5).sum()),
                        int((d <= 10).sum()),
                    ]
                )
    save(
        folder / "print.csv",
        [
            "rank",
            "shift",
            "wet",
            "threshold",
            "pixels",
            "nearest_m",
            "within5",
            "within10",
        ],
        out,
    )
