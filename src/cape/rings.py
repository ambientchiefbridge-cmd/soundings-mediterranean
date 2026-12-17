"""Parallel comparisons of radial contrast. Bright and dark rims have distinct signs."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np

from strip import rows, save


def prep(folder, k, dates, n):
    images = []
    masks = []
    for e in dates:
        im = cv.imread(str(folder / f"{k}-{e}.jpg"))
        b, g, r = cv.split(
            cv.resize(im, (n, n), interpolation=cv.INTER_AREA).astype("int16")
        )
        masks.append((b - r > 3) & (g - r > 1) & (r < 175) & (g > 17))
        images.append(cv.GaussianBlur(g.astype("float32"), (5, 5), 0.72))
    water = np.sum(masks, axis=0) >= 2
    mask = (
        cv.erode(
            water.astype("uint8"), cv.getStructuringElement(cv.MORPH_ELLIPSE, (23, 23))
        )
        > 0
    )
    return images, mask


def kernel(r):
    t = np.arange(-21, 22) * 0.5
    d = np.hypot(t[:, None], t)

    def weight(z):
        a = np.exp(-0.5 * ((d - z) / 0.37) ** 2)
        return a / a.sum()

    return (weight(r) - 0.5 * (weight(r - 1.5) + weight(r + 1.5))).astype("float32")


def rays(images, x, y, r):
    t = np.arange(36) * (np.pi / 18)
    rr = r + np.array([-1.5, 0.0, 1.5])[:, None]
    a = x + 2 * rr * np.cos(t)
    b = y + 2 * rr * np.sin(t)
    return np.array(
        [
            cv.remap(z, a.astype("float32"), b.astype("float32"), cv.INTER_LINEAR)
            for z in images
        ]
    )


def test(images, wet, control):
    n = len(wet)
    m = n // 2
    use = wet.copy()
    if control:
        use[:] = True
        use[:22] = use[-22:] = use[:, :22] = use[:, -22:] = False
        use[m - 15 : m + 15, m - 40 : m + 40] = False
    else:
        use[:80] = use[-80:] = use[:, :80] = use[:, -80:] = False
        use[m - 53 : m + 53, m - 104 : m + 104] = False
    results = []
    if use.any():
        for r in [2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 7, 8]:
            z = np.stack([cv.filter2D(a, -1, kernel(r)) for a in images])
            for sign in [1, -1]:
                score = np.sort(z * sign, axis=0)[-2]
                score[~use] = 0
                top = (score >= 1.2) & (
                    cv.dilate(score, np.ones((9, 9), "uint8")) == score
                )
                y, x = np.where(top)
                if not len(y):
                    continue
                for i in np.argsort(-score[y, x], kind="stable")[:35]:
                    X, Y = x[i], y[i]
                    v = sign * rays(images, X, Y, r)
                    margin = v[:, 1] - np.maximum(v[:, 0], v[:, 2])
                    count = (margin > 0).sum(axis=1)
                    joint = (margin > 0).sum(axis=0) >= 2
                    cover = int(joint.sum())
                    val = float(score[Y, X])
                    if cover < 10:
                        continue
                    grade = (cover / 36) ** 2 * min(val, 12)
                    results.append(
                        (
                            round(grade, 4),
                            cover,
                            round(val, 2),
                            int(X),
                            int(Y),
                            r,
                            sign,
                            *[int(t) for t in count],
                        )
                    )
    return sorted(results, reverse=True), int(use.sum())


def run(cache, out):
    import groups

    triples = []
    summary = []
    allmarks = []
    for frame in (
        [{"id": "Palmavera", "X": 435956, "Y": 4494106}]
        + rows(out / "frames.csv")
        + rows(out / "north.csv")
    ):
        k = frame["id"]
        control = k == "Palmavera"
        n = 320 if control else 960
        folder = cache / ("land" if control else "img")
        dates = ["25", "19", "06"] if control else ["coast", "19", "06"]
        images, mask = prep(folder, k, dates, n)
        found, total = test(images, mask, control)
        triples.append(groups.check(cache, k, n, mask, found))
        marks = []
        for grade, cover, score, x, y, r, sgn, *counts in found:
            X = int(frame["X"]) + (x + 0.5 - n / 2) * 0.5
            Y = int(frame["Y"]) - (y + 0.5 - n / 2) * 0.5
            if any((a[1] - X) ** 2 + (a[2] - Y) ** 2 < 6**2 for a in marks):
                continue
            marks.append(
                [
                    k + "_" + str(len(marks) + 1),
                    X,
                    Y,
                    r,
                    sgn,
                    grade,
                    score,
                    cover,
                    *counts,
                ]
            )
            if len(marks) >= (22 if control else 10):
                break
        allmarks.extend(marks)
        summary.append([k, total, len(found), len(marks)])
        print(k, total, len(found), marks[:1], flush=True)
    save(
        out / "rings.csv",
        [
            "id",
            "X",
            "Y",
            "radius",
            "sign",
            "grade",
            "contrast",
            "rays",
            "rays_first",
            "rays19",
            "rays06",
        ],
        allmarks,
    )
    groups.write(out, triples)
    save(out / "screen.csv", ["id", "n_centres", "passing", "kept"], summary)


if __name__ == "__main__":
    cv.setNumThreads(1)
    run(*map(Path, sys.argv[1:3]))
