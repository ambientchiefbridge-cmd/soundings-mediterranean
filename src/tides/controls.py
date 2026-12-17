"""Neighbourhood controls on the wide frames. No image shifting or rotation fitting by year."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from pyproj import Transformer
from transects import write


def score(z, X, Y, theta):
    a = np.radians(theta)
    scores = []
    for i in range(0, len(X), 200):
        x = X[i : i + 200, None, None]
        y = Y[i : i + 200, None, None]
        u = np.arange(-22, 23)[None, :, None]
        d = np.arange(-1, 1.01, 0.5)[None, None, :]

        def ribbon(t, x=x, y=y, u=u, d=d):
            col = (x - 547200 + u * np.cos(a) - (d + t) * np.sin(a)) / 0.4 - 0.5
            row = (4332000 - y + u * np.sin(a) + (d + t) * np.cos(a)) / 0.4 - 0.5
            arr = cv.remap(
                z,
                col.reshape(-1, 225).astype("float32"),
                row.reshape(-1, 225).astype("float32"),
                cv.INTER_LINEAR,
            ).reshape(-1, 45, 5)
            return np.median(arr, axis=2)

        l, h = ribbon(-6), ribbon(6)
        c = ribbon(0)
        s = np.minimum(np.minimum(c, ribbon(-16)) - l, np.minimum(c, ribbon(16)) - h)
        scores.extend(np.median(s, axis=1))
    return np.array(scores)


def run(folder, out):
    table = []
    x, y = np.meshgrid(np.arange(-96, 97, 4), np.arange(-96, 97, 4))
    ok = x * x + y * y >= 40**2
    x = np.r_[0, x[ok]] + 547702
    y = np.r_[0, y[ok]] + 4331780
    for e in ("coast", "19"):
        im = cv.imread(str(folder / f"S30-{e}.jpg"))
        z = cv.GaussianBlur(im[:, :, 1].astype("float32"), (0, 0), 0.55 / 0.4)
        val = np.stack([score(z, x, y, t) for t in np.arange(12) * 15 + 63.5])
        best = val[:, 1:].max(0)
        j = best.argmax() + 1
        table.append(
            [
                e,
                round(float(val[0, 0]), 2),
                len(x) - 1,
                int((val[0, 1:] >= val[0, 0]).sum()),
                int((best >= val[0, 0]).sum()),
                round(float(best.max()), 2),
                x[j],
                y[j],
            ]
        )
    write(
        out,
        "neighbours",
        "series score centres at_fixed at_any best best_X best_Y",
        table,
    )
    # Molentis side of the 1 April 2010 station table, De Muro et al., fig. 9 and table below.
    coords = [
        (547858, 4331620),
        (547960, 4331690),
        (547814, 4331729),
        (547808, 4331850),
        (547710, 4331830),
        (547731, 4331873),
        (547792, 4331869),
        (548019, 4331731),
        (548041, 4331739),
    ]
    transform = Transformer.from_crs(32632, 7791, always_xy=True)
    a = np.radians(63.5)
    results = []
    for i, (E, N) in enumerate(coords, 9):
        x, y = transform.transform(E, N)
        dx = x - 547702
        dy = 4331780 - y
        u = dx * np.cos(a) + dy * np.sin(a)
        v = dy * np.cos(a) - dx * np.sin(a)
        results.append(
            [
                f"LVM{i:02d}",
                E,
                N,
                round(float(np.hypot(dx, dy)), 1),
                round(float(np.hypot(max(0, abs(u) - 22), abs(abs(v) - 6))), 1),
            ]
        )
    write(out, "stations", "sample E32632 N32632 midpoint_m nearer_axis_m", results)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
