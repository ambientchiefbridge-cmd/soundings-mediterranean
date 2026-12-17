import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from selectors_coast import save

epochs = ["54", "68", "77", "97", "06", "16", "19", "coast", "25"]


def extract(folder, extra):
    u, d = np.meshgrid(np.arange(-36, 36.01, 0.25), np.arange(-18, 18.01, 0.25))
    t = np.radians(63.5)
    x = 547702 + u * np.cos(t) - d * np.sin(t)
    y = 4331780 - u * np.sin(t) - d * np.cos(t)
    profiles = {}
    for e in epochs + ["98", "03", "04", "06i", "10", "13", "22i"]:
        im = cv.imread(str((folder if e in epochs else extra) / f"X-{e}.jpg"))
        pp = len(im) / 192
        z = cv.GaussianBlur(im[:, :, 1].astype("float32"), (0, 0), 0.32 * pp)
        profiles[e] = cv.remap(
            z,
            ((x - 547651) * pp - 0.5).astype("float32"),
            ((4331921 - y) * pp - 0.5).astype("float32"),
            cv.INTER_LINEAR,
        )
    return profiles, u[0], d[:, 0]


def run(folder, extra, out):
    z, u, d = extract(folder, extra)
    register(z, u, d, out)
    tests = []
    profile = []
    track = []
    for e, a in z.items():
        vals = {}
        for j in np.flatnonzero((d >= 1) & (d <= 4)):
            w = np.minimum(a[j - 6], a[j + 6]) - a[j]
            q = w[(u >= -8) & (u <= 8)]
            vals[j] = (float(np.median(q)), w)
        best = max(vals, key=lambda j: vals[j][0])
        q, val = vals[best]
        fixed = vals[82][1]
        b = (u >= -8) & (u <= 8)
        tests.append(
            [
                e,
                d[best],
                round(float(np.median(fixed[b])), 2),
                round(q, 2),
                int((val[b] > 0).sum()),
                int((val[b] > 5).sum()),
                round(float(np.median(val[(u >= -26) & (u <= -10)])), 2),
                round(float(np.median(val[(u >= 10) & (u <= 26)])), 2),
            ]
        )
        for off, v in zip(d, np.median(a[:, b], axis=1)):
            profile.append([e, off, round(float(v), 2)])
        for j in np.arange(-34, 35, 1):
            region = (u >= j - 0.5) & (u <= j + 0.5)
            track.append([e, j, round(float(np.median(val[region])), 2)])
    save(
        out / "filament.csv",
        [
            "layer",
            "best_offset_m",
            "median_fixed",
            "median_best",
            "positive_of_65",
            "above5_of_65",
            "upcoast_median",
            "downcoast_median",
        ],
        tests,
    )
    save(out / "section.csv", ["layer", "offset_m", "median_green"], profile)
    save(out / "track.csv", ["layer", "station_m", "contrast"], track)


def register(z, u, d, out):
    # Fit on either side of the station range separately. No pixels from the test rectangle.
    rows = []
    ref = z["19"]
    for e, a in z.items():
        for label, lo, hi in [("NW", -30, -14), ("SE", 14, 30)]:
            y, x = np.where(
                (u[None, :] >= lo) & (u[None, :] <= hi) & (np.abs(d[:, None]) <= 13)
            )
            patch = ref[min(y) : max(y) + 1, min(x) : max(x) + 1]
            search = a[min(y) - 16 : max(y) + 17, min(x) - 20 : max(x) + 21]
            cc = cv.matchTemplate(search, patch, cv.TM_CCOEFF_NORMED)
            _, corr, _, (i, j) = cv.minMaxLoc(cc)
            dx = i - 20
            dy = j - 16
            k = np.flatnonzero(abs(u) <= 8) + dx
            c = np.where(d == 2.5)[0][0] + dy
            val = np.minimum(a[c - 6], a[c + 6]) - a[c]
            test = val[k]
            rows.append(
                [
                    e,
                    label,
                    dx * 0.25,
                    dy * 0.25,
                    round(corr, 3),
                    round(float(np.median(test)), 2),
                    int((test > 5).sum()),
                ]
            )
    save(
        out / "registration.csv",
        [
            "layer",
            "fit_end",
            "along_m",
            "across_m",
            "correlation",
            "median",
            "above5_of_65",
        ],
        rows,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
