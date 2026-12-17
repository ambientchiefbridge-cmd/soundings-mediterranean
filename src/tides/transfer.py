"""Transfer the Punta Molentis template to all survey tiles on a coarse regular grid."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from controls import score, write
from images import rows


def run(cache, out):
    rr = []
    for row in rows("frames"):
        k = row["id"]
        a, b = [cv.imread(str(cache / f"{k}-{s}.jpg")) for s in ("coast", "19")]
        green = [
            cv.GaussianBlur(im[:, :, 1].astype("float32"), (0, 0), 0.55 / 0.4)
            for im in [a, b]
        ]
        x, y = np.meshgrid(np.arange(-360, 361, 16), np.arange(-360, 361, 16))
        # Avoid centre credits, and any sample closer than 40 m to the target.
        ok = (abs(x) > 90) | (abs(y) > 50)
        if k == "S30":
            ok &= (x - 102) ** 2 + (y - 180) ** 2 >= 40**2
        p = a[(1000 - 2.5 * y).astype(int), (1000 + 2.5 * x).astype(int)].astype(float)
        ok &= (
            (p[:, :, 0] - p[:, :, 2] > 7)
            & (p[:, :, 1] - p[:, :, 2] > 5)
            & (p[:, :, 2] < 150)
            & (p[:, :, 1] > 25)
        )
        x = x[ok]
        y = y[ok]
        best = -1e6
        bx = by = deg = ""
        hits = 0
        for t in np.arange(12) * 15 + 63.5:
            if not len(x):
                break
            # score() expects coordinates in the S30 frame.
            z = score(green[0], x + 547600, y + 4331600, t)
            select = z > 0
            if not select.any():
                continue
            h = score(green[1], x[select] + 547600, y[select] + 4331600, t)
            q = np.minimum(z[select], h)
            hits += int((np.round(q, 2) >= 27.48).sum())
            i = q.argmax()
            if q[i] > best:
                best = float(q[i])
                bx = int(row["X"]) + x[select][i]
                by = int(row["Y"]) + y[select][i]
                deg = t
        rr.append(
            [
                k,
                len(x),
                len(x) * 12,
                hits,
                round(best, 2) if bx != "" else "",
                bx,
                by,
                deg,
            ]
        )
        print(rr[-1], flush=True)
    write(
        out,
        "transfer",
        "id points trials both_ge_27_48 best_after_positive22 X Y angle",
        rr,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
