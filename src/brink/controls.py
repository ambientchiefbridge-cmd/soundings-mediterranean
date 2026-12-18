"""Post hoc geometry diagnostics and a retrospective excavation comparison."""

import cv2 as cv
import numpy as np

from ..survey_tables import rows, save
from . import rooms


def exposure(folder):
    im = cv.imread(str(folder / "img/E075.jpg"))
    m = rooms.zones(im)[1]
    g = cv.GaussianBlur(im[:, :, 1], (5, 5), 0.9)
    p = g.astype("float32")
    e = cv.boxFilter(np.abs(p - cv.GaussianBlur(p, (19, 19), 3)), -1, (66, 66))
    trials = []
    for kind, a in [("raw", g), ("clahe", cv.createCLAHE(3, (32, 32)).apply(g))]:
        h = rooms.hypotheses(rooms.segments(a))
        h = h[np.all((h[:, :2] >= 82) & (h[:, :2] < 1518), axis=1)]
        h = np.vstack(
            [
                b[np.min(rooms.at(m, rooms.mesh(b))[:, :, :, 1].sum(2), axis=1) >= 9]
                for b in np.array_split(h, 10)
            ]
        )
        s = rooms.score(g, rooms.mesh(h))
        w = e[np.int32(h[:, 1]), np.int32(h[:, 0])]
        near = np.max(abs(h[:, :2] - [920, 555]), axis=1) < 61
        for denom in (0, 1.5, 3):
            v = s / (w + denom) if denom else s
            i = np.where(near)[0][v[near].argmax()]
            keep = rooms.top(h, v, np.ones(len(h), bool))
            trials.append(
                [
                    kind,
                    denom,
                    len(h),
                    near.sum(),
                    (v >= v[i]).sum(),
                    near[keep].sum(),
                    round(float(v[i]), 3),
                ]
            )
    save(
        folder / "exposure.csv",
        ["seed", "add", "total", "inside", "at_least_as_high", "inside_top5", "score"],
        trials,
    )


def axis(folder):
    # Does the link between two inspected proposals recur? Keep the test fixed over all years.
    a, b = np.array(
        [
            [float(p["east"]), float(p["north"])]
            for p in rows(folder / "inset.csv")
            if p["rank"] in ("2", "4") and p["zone"] == "sea"
        ]
    ) - [128, 110]
    e = b - a
    n = np.array([e[1], -e[0]]) / np.linalg.norm(e)
    v = np.linspace(a, b, 39)
    shift = np.array([[x, y] for x in range(-16, 17, 8) for y in range(-16, 17, 8)])
    mesh = (
        v[None, :, None, :]
        + n[None, None, None, :] * np.array([-4, 0, 4])[None, None, :, None]
        + shift[:, None, None, :]
    )

    def sample(img):
        x, y = map(
            np.float32, np.moveaxis(mesh.reshape(-1, 3, 2), 2, 0) * len(img) / 160
        )
        return (
            cv.remap(img, x - 0.5, len(img) - 0.5 - y, cv.INTER_LINEAR)
            .reshape(25, 39, 3)
            .astype(float)
        )

    # Use the survey mask from the 400 m inset, cropped to this 160 m follow-up.
    wet = rooms.zones(cv.imread(str(folder / "img/NCS.jpg")))[0][520:1160, 512:1152]
    valid = sample(wet).min(2).sum(1)
    ok = valid >= 35
    out = []
    for year in [1963, 1993, 2014, 2019]:
        g = cv.imread(str(folder / f"axis-{year}.jpg"))[:, :, 1]
        g = cv.resize(g, (320, 320), interpolation=cv.INTER_AREA)
        left, mid, right = sample(cv.GaussianBlur(g, (3, 3), 0.65)).transpose(2, 0, 1)
        dip = (left + right) / 2 - mid
        for j, (dx, dy) in enumerate(shift):
            out.append(
                [
                    year,
                    dx,
                    dy,
                    int(ok[j]),
                    int(valid[j]),
                    round(np.median(dip[j]), 2),
                    int((dip[j] > 0).sum()),
                ]
            )
    save(
        folder / "axis_check.csv",
        ["year", "dx", "dy", "wet", "blue", "median", "positive"],
        out,
    )


def winners(folder):
    # Give each matched shift the same chance to beat every other location in its own set.
    r = rows(folder / "controls.csv")
    out = []
    for i in range(0, len(r), 9):
        h = r[i : i + 9]
        good = [t for t in h if int(t["usable"])]
        if len(good) < 5 or h[0] not in good:
            continue
        s, t = np.array([[float(q["c1963"]), float(q["c2019"])] for q in good]).T
        w = [
            int(q["shift"])
            for q, a, b in zip(good, s, t)
            if a == s.max() and b == t.max() and (s == a).sum() == (t == b).sum() == 1
        ]
        out.append(
            [
                *[h[0][k] for k in ("id", "zone", "rank")],
                len(good) - 1,
                w[0] if w else -1,
            ]
        )
    save(folder / "best.csv", ["id", "zone", "rank", "shifts", "winner"], out)
