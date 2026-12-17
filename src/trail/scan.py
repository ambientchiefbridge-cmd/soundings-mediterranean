"""Compare multiple forms of low circular relief in turbid water. Image intensities only."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
import rasterio
from lag import base
from rasterio.transform import from_origin
from rasterio.warp import reproject

sys.path.insert(0, str(base / "src/cape"))
from strip import rows, save


def water(tile):
    a = np.zeros((480, 480), np.uint8)
    with rasterio.open(tile) as f:
        reproject(
            rasterio.band(f, 1),
            a,
            dst_crs="EPSG:7791",
            dst_transform=from_origin(455200, 4398400, 10, 10),
        )
    _, cc = cv.connectedComponents((a == 80).astype("uint8"))
    return cv.distanceTransform((cc == cc[298, 278]).astype("uint8"), cv.DIST_L2, 5)


def mask(ds, x, y):
    x0 = x - 455200 - 240
    y0 = 4398400 - y - 240
    a = (
        np.pad(ds, ((0, 4), (0, 4)))[
            (y0 + np.arange(480))[:, None] // 10, (x0 + np.arange(480)) // 10
        ]
        * 10
    )
    use = (a >= 20) & (a <= 220)
    use[:40] = use[-40:] = use[:, :40] = use[:, -40:] = False
    use[215:265, 174:306] = False
    return use


def load(folder, k, dates):
    return np.stack(
        [
            cv.GaussianBlur(
                cv.resize(
                    cv.imread(str(folder / f"{k}-{e}.jpg")),
                    (480, 480),
                    interpolation=cv.INTER_AREA,
                )[:, :, 1].astype("float32"),
                (7, 7),
                1.0,
            )
            for e in dates
        ]
    )


def band(r):
    t = np.arange(-35, 36)
    d = np.hypot(t[:, None], t)
    w = max(1.0, r * 0.14)

    def ring(a):
        v = np.exp(-0.5 * ((d - a) / w) ** 2)
        return v / v.sum()

    return (ring(r) - 0.5 * (ring(0.46 * r) + ring(1.54 * r))).astype("float32")


def support(z, x, y, r, s, kind):
    a = np.arange(32) * np.pi / 16
    rr = (np.array([0.46, 1, 1.54]) if kind == "rim" else np.array([0.4, 0.7, 1.45]))[
        :, None
    ] * r
    xx = (x + np.cos(a) * rr).astype("float32")
    yy = (y + np.sin(a) * rr).astype("float32")
    b = s * np.array([cv.remap(v, xx, yy, cv.INTER_LINEAR) for v in z])
    gap = (
        b[:, 1] - np.maximum(b[:, 0], b[:, 2])
        if kind == "rim"
        else np.minimum(b[:, 0], b[:, 1]) - b[:, 2]
    )
    return (gap > 1).sum(1), int((gap > 1).all(0).sum()), np.median(gap, axis=1)


def search(z, use):
    results = []
    if not use.any():
        return []
    for r in (5, 7, 9, 12, 16, 20):
        for kind in ("rim", "patch"):
            if kind == "rim":
                resp = np.stack([cv.filter2D(a, -1, band(r)) for a in z])
            else:
                resp = np.stack(
                    [
                        cv.GaussianBlur(a, (0, 0), 0.46 * r)
                        - cv.GaussianBlur(a, (0, 0), r)
                        for a in z
                    ]
                )
            for s in [1, -1]:
                v = (s * resp).min(0)
                v[~use] = 0
                yy, xx = np.where(
                    (v > 1) & (cv.dilate(v, np.ones((11, 11), "uint8")) == v)
                )
                for i in np.argsort(-v[yy, xx], kind="stable")[:15]:
                    x, y = xx[i], yy[i]
                    num, both, _md = support(z, x, y, r, s, kind)
                    if both < 8:
                        continue
                    grade = (both / 32) ** 2 * min(12, float(v[y, x]))
                    results.append(
                        (
                            round(grade, 4),
                            both,
                            int(x),
                            int(y),
                            kind,
                            r,
                            s,
                            *[int(t) for t in num],
                        )
                    )
    top = []
    for q in sorted(results, reverse=True):
        same = [a for a in top if a[4] == q[4]]
        if len(same) >= 10 or any(
            np.hypot(q[2] - a[2], q[3] - a[3]) < max(a[5], q[5]) * 1.3 for a in same
        ):
            continue
        top.append(q)
        if len(top) == 20:
            break
    return top


def run(cache, out, tile):
    ds = water(tile)
    checks = []
    dim = []
    frames = []
    for f in rows(out / "frames.csv"):
        k = f["id"]
        x0, y0 = int(f["X"]), int(f["Y"])
        use = mask(ds, x0, y0)
        dates = load(cache, k, ["06", "25"])
        p = search(dates, use)
        restricted = (
            use
            & (cv.dilate(dates[0], np.ones((19, 19), "uint8")) < 121)
            & (cv.dilate(dates[1], np.ones((19, 19), "uint8")) < 158)
        )
        p2 = search(dates, restricted)
        frames.append([k, int(use.sum()), len(p), int(restricted.sum()), len(p2)])
        if not p and not p2:
            continue
        more = load(cache, k, ["16", "19", "54"])
        for kind, vset, valid, dest in [
            ("", "main", use, checks),
            ("low", "detail", restricted, dim),
        ]:
            for i, (grade, both, x, y, t, r, s, a, b) in enumerate(
                p if vset == "main" else p2
            ):
                num, shared, _med = support(more[:2], x, y, r, s, t)
                early = support(more[2:], x, y, r, s, t)[0][0]
                controls = []
                for off in [2 * r + 12, 2 * r + 25]:
                    for ang in np.arange(24) * np.pi / 12:
                        u = x + round(off * np.cos(ang))
                        v = y + round(off * np.sin(ang))
                        if 40 <= u < 440 and 40 <= v < 440 and valid[v, u]:
                            controls.append(support(more[:2], u, v, r, s, t)[1])
                dest.append(
                    [
                        f"{k}_{kind}{i + 1}",
                        x0 + x - 239.5,
                        y0 - y + 239.5,
                        t,
                        r,
                        s,
                        grade,
                        a,
                        b,
                        both,
                        *num,
                        shared,
                        early,
                        len(controls),
                        sum(c >= shared for c in controls),
                    ]
                )
        print(k, len(p), flush=True)
    save(
        out / "screen.csv",
        ["id", "centres", "retained", "dimmer_centres", "dimmer_retained"],
        frames,
    )
    for name, v in [("checks", checks), ("dimmer", dim)]:
        save(
            out / (name + ".csv"),
            [
                "id",
                "X",
                "Y",
                "shape",
                "scale_m",
                "sign",
                "score",
                "rays06",
                "rays25",
                "both_search",
                "rays16",
                "rays19",
                "both_extra",
                "rays54",
                "controls",
                "at_least_as_good",
            ],
            v,
        )


if __name__ == "__main__":
    cv.setNumThreads(1)
    run(*map(Path, sys.argv[1:4]))
