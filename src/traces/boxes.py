"""Independent four-sided search, including the vicinity of H12. This is a template test, not a classifier."""

import numpy as np, cv2 as cv, sys
from pathlib import Path
from giens import scan, load, north, west


def probe(z, mode, dest):
    s = cv.medianBlur(z, 5)
    shore = np.argmax(s >= -0.3, axis=1)
    good = (z < -0.3) & (z > -10)
    ok = cv.erode(
        good.astype("uint8"),
        np.ones((43, 43), "uint8"),
        borderType=cv.BORDER_CONSTANT,
        borderValue=0,
    )
    y, x = np.nonzero(ok[::3, ::3])
    x = x * 3
    y = y * 3
    hit = (shore[y] - x >= 30) & (shore[y] - x <= 450)
    y, x = y[hit], x[hit]
    best, code, specs = fit(z, x, y)
    X = west + x
    Y = north - y
    focus = (Y > 6222750) & (Y <= 6223450)
    local = np.hypot(X - 955134, Y - 6223016) <= 100
    rows = []
    maxima = []
    for key, zone in [("near_H12", local), ("core", focus), ("flanks", ~focus)]:
        pick = np.flatnonzero(zone)
        order = pick[np.argsort(-best[pick], kind="stable")]
        rows.append(
            [
                key,
                len(pick),
                int(sum(best[pick] >= 0.15)),
                *np.percentile(best[pick], [50, 95, 99, 100]).round(4),
            ]
        )
        selected = []
        for p in order:
            if all(np.hypot(x[p] - x[q], y[p] - y[q]) >= 35 for q in selected):
                selected.append(p)
                maxima.append(
                    [
                        key,
                        len(selected),
                        X[p],
                        Y[p],
                        *specs[code[p]],
                        round(float(best[p]), 4),
                        round(float(z[y[p], x[p]]), 2),
                        mode[y[p], x[p]],
                    ]
                )
            if len(selected) == 10:
                break
    scan.write(dest / "boxes.csv", "zone centres above_015 median p95 p99 max", rows)
    scan.write(
        dest / "leaders.csv",
        "zone rank X Y angle length width minimum_rise_m centre_z cover_code",
        maxima,
    )
    # Repeat locally at every node and five degrees to reduce alignment losses.
    i, j = np.nonzero(ok)
    within = (
        (np.hypot(west + j - 955134, north - i - 6223016) <= 100)
        & (shore[i] - j >= 30)
        & (shore[i] - j <= 450)
    )
    i, j = i[within], j[within]
    raw, ids, choices = fit(z, j, i, 5)
    q = np.argmax(raw)
    scan.write(
        dest / "fine.csv",
        "centres poses above_015 max X Y angle L W",
        [
            [
                len(i),
                len(choices),
                int((raw >= 0.15).sum()),
                round(float(raw[q]), 4),
                west + j[q],
                north - i[q],
                *choices[ids[q]],
            ]
        ],
    )
    print(rows)


def fit(z, x, y, step_deg=10):
    a = cv.GaussianBlur(np.clip(z, -10, 0), (0, 0), 1.0)
    best = np.full(len(x), -np.inf, "float32")
    code = np.zeros(len(x), "int32")
    specs = []
    # Use seven samples along the middle 70% of a side, at three parallel offsets.
    # Each lookup shifts all centres by the same amount, so it can use a single array gather.
    idx = y * a.shape[1] + x
    af = a.ravel()
    for degrees in range(0, 180, step_deg):
        t = np.deg2rad(degrees)
        u = np.array([np.cos(t), -np.sin(t)])
        v = np.array([-u[1], u[0]])
        for L, W in [(12, 12), (18, 12), (24, 18), (24, 24)]:
            if L == W and degrees >= 90:
                continue
            specs.append([degrees, L, W])
            score = np.full(len(x), np.inf, "float32")
            for along, normal, l, w in [(u, v, L, W), (v, u, W, L)]:
                for sign in [-1, 1]:
                    across = []
                    for off in [-4, 0, 4]:
                        total = np.zeros(len(x), "float32")
                        for step in np.linspace(-0.35, 0.35, 7):
                            dx, dy = np.rint(
                                along * l * step + normal * (w / 2 + off) * sign
                            ).astype(int)
                            total += af[idx + dy * a.shape[1] + dx]
                        across.append(total / 7)
                    score = np.minimum(
                        score, across[1] - np.maximum(across[0], across[2])
                    )
            k = score > best
            best[k] = score[k]
            code[k] = len(specs) - 1
    return best, code, specs


if __name__ == "__main__":
    tiles, folder, dest = map(Path, sys.argv[1:])
    probe(*load(tiles, folder)[:2], dest)
