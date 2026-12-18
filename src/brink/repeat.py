"""Search equal displacement windows in the two other surveys."""

from concurrent.futures import ThreadPoolExecutor

import cv2 as cv
import numpy as np

from ..survey_tables import rows, save
from .rooms import at, mesh, score, zones


def offsets(h):
    # Centre, then clockwise from north. Search each at 25 offsets within +/-1 m.
    t = np.arange(8) * np.pi / 4
    pos = np.vstack([[0, 0], np.stack([np.sin(t), -np.cos(t)], 1) * 48])
    points = np.repeat(h[:, None, :], 9, axis=1)
    points[:, :, :2] += pos
    shift = np.repeat(points[:, :, None, :], 25, axis=2)
    shift[:, :, :, :2] += np.array(
        [[u, v] for u in range(-4, 5, 2) for v in range(-4, 5, 2)]
    )
    return points.reshape(-1, 4), shift.reshape(-1, 4)


def heldout(folder, k, marks):
    g = cv.imread(str(folder / "img" / (k + ".jpg")))
    masks = zones(g)
    if not marks:
        return [], []
    h = np.array(
        [
            [
                4 * float(r["east"]) - 0.5,
                1599.5 - 4 * float(r["north"]),
                np.deg2rad(float(r["angle"])),
                int(r["size"]),
            ]
            for r in marks
        ]
    )
    points, shift = offsets(h)
    m = mesh(points)
    acceptable = np.stack(
        [np.min(at(mask, m)[:, :, :, 1].sum(2), axis=1) >= 9 for mask in masks]
    ).reshape(2, len(h), 9)
    valid = acceptable[[int(r["zone"] == "land") for r in marks], np.arange(len(h))]
    valid[:, 0] = True  # selected in unrounded coordinates
    other = []
    # DLS samples at 0.5 m. Use the same physical template and shift for each year.
    for year in [1963, 2019]:
        a = cv.imread(str(folder / "img" / f"{k}-{year}.jpg"))[:, :, 1]
        im = cv.GaussianBlur(a, (3, 3), 0.65)
        m2 = tuple((v + 0.5) / 2 - 0.5 for v in mesh(shift))
        cover = at(np.uint8((a > 3) & (a < 252)), m2).mean((1, 2, 3)).reshape(-1, 9, 25)
        valid &= cover.min(axis=2) >= 0.95
        other.append(np.round(score(im, m2).reshape(-1, 9, 25).max(2).astype(float), 3))
    a, b = other
    out = []
    control = []
    for i, r in enumerate(marks):
        key = [k, r["zone"], r["rank"]]
        usable = valid[i].copy()
        usable[0] = False
        for j in range(9):
            control.append(key + [j, int(valid[i, j]), a[i, j], b[i, j]])
        n = usable.sum()
        out.append(
            key
            + [
                int(valid[i, 0]),
                n,
                a[i, 0],
                b[i, 0],
                int((a[i, usable] >= a[i, 0]).sum()),
                int((b[i, usable] >= b[i, 0]).sum()),
                round(min(a[i, 0], b[i, 0]), 3),
            ]
        )
    return out, control


def compare(folder):
    marks = rows(folder / "marks.csv")
    with ThreadPoolExecutor(3) as pool:
        out, control = zip(
            *pool.map(
                lambda k: heldout(folder, k, [r for r in marks if r["id"] == k]),
                [r["id"] for r in rows(folder / "counts.csv")],
            )
        )
    save(
        folder / "repeat.csv",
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
        [row for group in out for row in group],
    )
    save(
        folder / "controls.csv",
        ["id", "zone", "rank", "shift", "usable", "c1963", "c2019"],
        [row for group in control for row in group],
    )
