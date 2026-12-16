"""Explore the L'Almanarre section with pre-defined map bounds and explicit threshold sensitivity."""

import sys
from pathlib import Path
import numpy as np, cv2 as cv
from terrain import scan, mosaic


def run(folder, dest):
    x0, y0 = 954000, 6225200
    z = mosaic(folder, x0, y0, 1700, 4200)
    # Compare the large lows in the lee of the mapped ledge. This window and levels are exploratory.
    sect = z[700:1200, 650:980]
    shapes = []
    for cm in [495, 505, 510, 515, 520, 525, 530, 535]:
        low = (sect > -40) & (sect < -cm / 100)
        mask = cv.morphologyEx(
            low.astype("uint8"), cv.MORPH_OPEN, np.ones((5, 5), "uint8")
        )
        n, labels, stats, centres = cv.connectedComponentsWithStats(mask)
        for i in range(1, n):
            x, y, w, h, count = map(int, stats[i])
            if count < 1000:
                continue
            px, py = centres[i]
            X = x0 + 650 + px
            Y = y0 - 700 - py
            shapes.append(
                [
                    cm,
                    round(X, 1),
                    round(Y, 1),
                    w,
                    h,
                    count,
                    round(float(np.median(sect[labels == i])), 2),
                ]
            )
    scan.write(
        dest / "lows.csv",
        "threshold_cm_below_IGN69 X Y width height nodes median_z",
        shapes,
    )
    # West to east. Pool seven metres along northing for the grid. Report sparse XYZ separately.
    pts = np.loadtxt(
        next(folder.glob("*_0954_6225_PTS_*.xyz")),
        encoding="utf-8-sig",
        usecols=(0, 1, 2),
    )
    rows = []
    for Y in (6224350, 6224220, 6224120):
        a = pts[abs(pts[:, 1] - Y) <= 3.5]
        for X in range(954510, 954951, 5):
            p = a[abs(a[:, 0] - X) < 2.5, 2]
            v = z[y0 - Y - 3 : y0 - Y + 4, X - x0 - 2 : X - x0 + 3]
            rows.append(
                [
                    X,
                    Y,
                    round(float(np.median(v)), 3),
                    len(p),
                    round(float(np.median(p)), 3) if len(p) else "",
                ]
            )
    scan.write(dest / "sections.csv", "X Y grid_z points point_z", rows)
    # A continuous shore-following corridor. Strip starts 75 m seaward of the first elevation >= -0.3 from the west.
    # Exclude obvious deep returns/no-data. Test near-surface elevation sensitivity using five-metre median cells.
    smooth = cv.medianBlur(z, 5)
    data = []
    for i in range(200, 4100):
        r = smooth[i]
        hits = np.where(r >= -0.3)[0]
        if not len(hits) or hits[0] < 450:
            continue
        shore = int(hits[0])
        a = r[shore - 450 : shore - 75]
        ok = (a > -30) & (a < 0)
        data.append(
            [
                y0 - i,
                x0 + shore,
                int(ok.sum()),
                int(((a >= -6) & (a <= -5)).sum()),
                *[int((ok & (a >= -t)).sum()) for t in (1.2, 1.6, 2)],
            ]
        )
    scan.write(
        dest / "corridor.csv",
        "Y shore_proxy_X submerged nodes_5_to_6m at_or_above_minus_1_2 at_or_above_minus_1_6 at_or_above_minus_2",
        data,
    )
    print("corridor", len(data), np.sum(data, axis=0)[2:])
    print("5.15 m cut", [r for r in shapes if r[0] == 515])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
