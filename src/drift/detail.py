"""Repeat fixed coordinates in the 2017 and 2022–23 high-resolution colour products."""

import cv2 as cv
import numpy as np

from ..survey_tables import rows, save
from . import offshore, screen
from .plan import source
from .screen import prepare


def closeup(file, width):
    a = cv.resize(cv.imread(str(file)), (width, width), interpolation=cv.INTER_AREA)
    b, g, r = cv.split(a.astype("float32"))
    wet = (b - r > 11) & (g - r > 4) & (r < 145)
    half = width // 2
    dx, dy = (58, 28) if width == 380 else (106, 50)
    wet[half - dy : half + dy, half - dx : half + dx] = False
    return cv.GaussianBlur(0.8 * g + 0.2 * b, (13, 13), 2.0), wet, None


def nearby(q, im):
    # Nearby translations on the original search lattice. Stay in the map core
    # and within both new frames, with a margin for the flanks and smoothing.
    _, wet, d = im
    x, y = int(q["col"]), int(q["row"])
    outer = "style" not in q
    step = 5 if outer else 3
    r = 70 if outer else 72
    dy, dx = np.mgrid[-r : r + 1 : step, -r : r + 1 : step]
    dx, dy = dx.ravel(), dy.ravel()
    xx, yy = x + dx, y + dy
    other = (
        (xx >= 120)
        & (xx < 1320)
        & (yy >= 120)
        & (yy < 1320)
        & ((dx**2 + dy**2) >= 50**2)
    )
    start = d[yy, xx]
    if outer:
        allowed = (start >= 70) & (start <= 400) & (np.abs(start - d[y, x]) <= 25)
    else:
        deg = np.deg2rad(float(q["angle"]))

        def along(m):
            return d[yy + round(m * np.sin(deg)), xx + round(m * np.cos(deg))]

        lo, hi, back = (18, 38, 40) if q["style"] == "broad" else (8, 22, 23)
        allowed = (
            (start >= lo)
            & (start <= hi)
            & (np.abs(start - d[y, x]) <= 5)
            & (np.minimum(along(-16), along(-back)) <= 5)
            & (along(30) >= start + 18)
        )
    keep = other & allowed & wet[yy, xx]
    return np.r_[0, dx[keep]], np.r_[0, dy[keep]], int(other.sum())


def sample(q, img, x, y):
    a = float(q["angle"])
    if "style" in q:
        return screen.profile(
            img, x, y, *screen.offsets(np.deg2rad(a), q["style"] == "broad")
        )[0]
    return offshore.profile(img, x, y, round(a / 11.25))


def run(img, tile, out):
    grid = {v["id"]: v for v in rows(out / "grid.csv")}
    picks = {
        v["id"]: v
        for table in ["segments", "shoals"]
        for v in rows(out / (table + ".csv"))
        if v["id"].startswith("F") and float(v["q_all"] or -100) > 2
    }
    extra = ("2017", "lidar")
    refs = {(v["id"], v["series"]): v for v in rows(source / "close.csv")}
    assert set(refs) == {(k, s) for k in picks for s in extra}
    result = []
    checks = []
    for k, q in picks.items():
        area = k[:3]
        loc = grid[area]
        seq = [
            prepare(img / f"{area}-{yr}.jpg", tile, int(loc["X"]), int(loc["Y"]), 1440)
            for yr in screen.years
        ]
        dx, dy, n = nearby(q, seq[0])
        # Apply the same 5 x 5 local perturbation to every start and baseline.
        # Index 12 is the published position. Never optimise over these offsets.
        offsets = np.mgrid[-2:3, -2:3].reshape(2, -1)
        dx = (dx[:, None] + offsets[0]).ravel()
        dy = (dy[:, None] + offsets[1]).ravel()
        profiles = [sample(q, f, dx + int(q["col"]), dy + int(q["row"])) for f in seq]
        for yr in extra:
            v = refs[k, yr]
            # Origin of the 1 m cells expressed as pixel centre indices.
            width = int(v["width"])
            x = float(q["X"]) - int(v["X"]) + (width - 1) / 2
            y = int(v["Y"]) - float(q["Y"]) + (width - 1) / 2
            assert (x, y) == (125, 124)
            profiles.append(
                sample(
                    q, closeup(img / f"{k}-{yr}.jpg", width), dx + int(x), dy + int(y)
                )
            )
        ranks = screen.lower(np.minimum.reduce(profiles)).reshape(-1, 25)
        valid = ranks[1:, 12] > -100
        ref = ranks[1:][valid]
        for threshold in [2, 3, 5]:
            checks.append(
                [
                    k,
                    threshold,
                    25,
                    int((ranks[0] > -100).sum()),
                    int((ranks[0] > threshold).sum()),
                    int(ranks[0, 12] > threshold),
                    len(ref),
                    int((ref > -100).sum()),
                    int((ref > threshold).sum()),
                    int((ref[:, 12] > threshold).sum()),
                ]
            )
        profiles = [f[12::25] for f in profiles]
        orig = np.minimum.reduce(profiles[:3])
        all5 = np.minimum.reduce(profiles)
        need = all5.shape[1] - 2

        def counts(a):
            return (a > 2).sum(axis=1)

        assert counts(orig)[0] == int(q["common"])
        vis = (all5 > -100).sum(axis=1)
        ranks = screen.lower(all5)
        base = ranks[1:][vis[1:] >= need]
        result.append(
            [
                k,
                need,
                counts(orig)[0],
                *[counts(f)[0] for f in profiles[3:]],
                vis[0],
                counts(all5)[0],
                round(float(ranks[0]), 3) if vis[0] >= need else "",
                n,
                len(dx) // 25 - 1,
                len(base),
                int((base > 2).sum()),
                round(float(base.max()), 3) if len(base) else "",
            ]
        )
    save(
        out / "sensitivity.csv",
        [
            "id",
            "threshold",
            "tested",
            "visible",
            "pass",
            "central_pass",
            "controls",
            "controls_visible",
            "controls_pass",
            "controls_central_pass",
        ],
        checks,
    )
    save(
        out / "detail.csv",
        [
            "id",
            "required",
            "original",
            "dof2017",
            "dof2022_23",
            "visible",
            "common",
            "q_all",
            "other",
            "geometry",
            "matched",
            "pass",
            "best",
        ],
        result,
    )
