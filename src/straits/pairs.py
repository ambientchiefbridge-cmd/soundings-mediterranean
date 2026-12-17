"""Paired stripes of either polarity at several scales, measured in two images."""

import csv
import sys
import time
from pathlib import Path

import cv2 as cv
import numpy as np
from selectors_coast import save


def load(folder, key):
    frames = []
    for epoch in ["coast", "19"]:
        im = cv.imread(str(folder / f"{key}-{epoch}.jpg"))
        if im is None or im.shape != (2000, 2000, 3):
            raise ValueError(key)
        frames.append(im)
    return frames


def prepare(frames):
    layers = []
    ok = np.ones((800, 800), bool)
    for im in frames:
        b, g, r = cv.split(
            cv.resize(im, (800, 800), interpolation=cv.INTER_AREA).astype(np.int16)
        )
        ok &= (b - r >= 6) & (g - r >= 4) & (g > 20) & (r < 156)
        layers.append(cv.GaussianBlur(g.astype("uint8"), (5, 5), 0.7))
    ok[370:430, 315:485] = False
    return cv.merge(layers + [ok.astype("uint8") * 255])


def candidates(frames):
    stack = prepare(frames)
    hits = []
    for angle in list(np.arange(24) * 7.5) + [63.5]:
        # North is up. Positive angles turn a line clockwise from grid east.
        M = cv.getRotationMatrix2D((399.5, 399.5), float(angle), 1)
        M[:, 2] += 160
        inv = cv.invertAffineTransform(M)
        arr = cv.warpAffine(stack, M, (1120, 1120))
        for L in [25, 45]:
            a, b, mask = cv.split(cv.blur(arr, (L, 1))[:, ::2])
            for h in [2, 4, 6, 8, 10]:
                w = round(h * 8 / 3)
                wet = cv.erode(mask, np.ones((w * 2 + 1, 1), "uint8"))[w:-w] >= 241
                for sign in [1, -1]:
                    scores = []
                    for z in (a, b):
                        p = z[w - h : -w - h]
                        c = z[w:-w]
                        q = z[w + h : -w + h]
                        l = z[: -2 * w]
                        r = z[2 * w :]
                        if sign == 1:
                            s = cv.min(
                                cv.subtract(cv.min(l, c), p),
                                cv.subtract(cv.min(r, c), q),
                            )
                        else:
                            s = cv.min(
                                cv.subtract(p, cv.max(l, c)),
                                cv.subtract(q, cv.max(r, c)),
                            )
                        scores.append(s)
                    s = cv.min(*scores)
                    s[~wet] = 0
                    if s.max() < 6:
                        continue
                    # Four distinct maxima per scale and pose, then remove overlap across poses.
                    for _ in range(4):
                        _, best, _, (u, v) = cv.minMaxLoc(s)
                        if best < 6:
                            break
                        x, y = inv @ np.array([2 * u, v + w, 1])
                        if 40 <= x < 760 and 40 <= y < 760:
                            hits.append(
                                (
                                    int(best),
                                    sign,
                                    float(x),
                                    float(y),
                                    float(angle),
                                    h,
                                    L,
                                )
                            )
                        s[max(0, v - 20) : v + 21, max(0, u - 10) : u + 11] = 0
    return hits


def evaluate(frames, hits):
    z = [
        cv.GaussianBlur(p[:, :, 1].astype("float32"), (11, 11), 0.55 / 0.4)
        for p in frames
    ]
    results = []
    for best, sign, x, y, angle, h, L in hits:
        t = np.radians(angle)
        u = np.arange(L) - L // 2
        d = np.array([-round(h * 8 / 3), -h, 0, h, round(h * 8 / 3)])[:, None]
        col = ((x + 0.5 + u * np.cos(t) - d * np.sin(t)) / 0.4 - 0.5).astype("float32")
        row = ((y + 0.5 + u * np.sin(t) + d * np.cos(t)) / 0.4 - 0.5).astype("float32")
        scores = []
        for layer in z:
            a, p, c, q, b = sign * cv.remap(layer, col, row, cv.INTER_LINEAR)
            scores.append(np.minimum(np.minimum(a, c) - p, np.minimum(b, c) - q))
        joint = np.minimum(*scores)
        m = float(np.median(joint))
        frac = float((joint > 0).mean())
        if m > 0:
            results.append(
                (round(m, 2), round(frac, 3), best, sign, x, y, angle, 2 * h, L - 1)
            )
    return sorted(results, reverse=True)


def scan(folder, row):
    key = row["id"]
    frames = load(folder, key)
    results = evaluate(frames, candidates(frames))
    found = []
    for m, frac, score, sign, x, y, angle, sep, length in results:
        X = round(int(row["X"]) + x - 399.5, 2)
        Y = round(int(row["Y"]) - y + 399.5, 2)
        if sum(v[5] == length for v in found) >= 6:
            continue
        if any(
            v[5] == length and (X - v[1]) ** 2 + (Y - v[2]) ** 2 < 32**2 for v in found
        ):
            continue
        found.append(
            [
                key + "_" + str(len(found) + 1),
                X,
                Y,
                angle,
                sep,
                length,
                "dark" if sign > 0 else "light",
                score,
                m,
                frac,
            ]
        )
        if len(found) >= 12:
            break
    return found


def run(folder, framefile, output):
    rows = list(csv.DictReader(framefile.open()))
    started = time.time()
    allrows = []
    for row in rows:
        marks = scan(folder, row)
        allrows.extend(marks)
        print(
            row["id"],
            round(time.time() - started, 1),
            len(marks),
            marks[:1],
            flush=True,
        )
    save(
        output,
        [
            "id",
            "X",
            "Y",
            "angle",
            "spacing_m",
            "length_m",
            "strips",
            "fast_score",
            "joint_median",
            "pass_fraction",
        ],
        allrows,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
