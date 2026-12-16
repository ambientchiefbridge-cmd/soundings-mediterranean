"""Find raised ridges and isolated objects on the 1 m ICGC WMS display grid."""

import math

import cv2
import numpy as np

cv2.setNumThreads(2)


def features(D, H):
    red = D[:, :, 2]
    valid = D[:, :, 3] > 0
    water = valid & (red >= 72) & (red <= 189)
    # Keep away from edges, unmapped areas and exposed land.
    interior = (
        cv2.erode(np.uint8(valid & (red <= 191)), np.ones((21, 21), np.uint8)) > 0
    )
    mask = water & interior
    # Rescale shaded relief for the line segment detector.
    shaded = H[:, :, 1].astype("float32")
    shade = np.clip(128 + (shaded - 205) * 6, 0, 255).astype("uint8")
    shade[~valid] = 128
    ridge = cv2.GaussianBlur(red.astype("float32"), (5, 5), 0.85)
    rough = cv2.blur(np.minimum(abs(shaded - 205), 35), (15, 15))
    line = cv2.createLineSegmentDetector(
        cv2.LSD_REFINE_STD, 0.8, 0.6, 2, 22.5, 0, 0.5
    ).detect(shade)[0]
    candidates = []
    if line is not None:
        l = line.reshape(-1, 2, 2)
        v = l[:, 1] - l[:, 0]
        length = np.linalg.norm(v, axis=1)
        centre = np.mean(l, axis=1)
        px = centre.round().astype(int)
        keep = (
            (length >= 17)
            & mask[px[:, 1], px[:, 0]]
            & (px.min(axis=1) > 26)
            & (px.max(axis=1) < len(D) - 26)
        )
        centre, v, length = centre[keep], v[keep], length[keep]
        if len(centre):
            v /= length[:, None]
            norm = np.column_stack((-v[:, 1], v[:, 0]))
            along = np.linspace(-0.42, 0.42, 15)
            mid = centre[:, None, :] + v[:, None, :] * (
                np.minimum(120, length)[:, None, None] * along[None, :, None]
            )
            samples = (
                mid[:, None, :, :]
                + np.arange(-19, 20)[None, :, None, None] * norm[:, None, None, :]
            )
            coords = np.rint(samples).astype(int).clip(0, len(D) - 1)
            z = ridge[coords[:, :, :, 1], coords[:, :, :, 0]]
            # Score the weaker of the two shoulders.
            geo = np.zeros(len(v)) - 1
            offsets = geo.copy()
            side = geo.copy()
            for flank in [4, 8, 12]:
                sel = np.arange(19 - min(7, flank - 1), 20 + min(7, flank - 1))
                heights = z[:, sel] - np.maximum(z[:, sel - flank], z[:, sel + flank])
                q = 0.6 * np.median(heights, axis=2) + 0.4 * np.percentile(
                    heights, 25, axis=2
                )
                arg = q.argmax(axis=1)
                peak = q.max(axis=1)
                k = peak > geo
                geo[k] = peak[k]
                offsets[k] = sel[arg[k]] - 19
                side[k] = flank
            pos = centre + norm * offsets[:, None]
            for idx in np.where(geo > 1.45)[0]:
                x, y = np.rint(pos[idx]).astype(int)
                if not mask[y, x]:
                    continue
                bg = np.mean(
                    [
                        rough[
                            tuple(np.rint(pos[idx] + n * norm[idx]).astype(int)[::-1])
                        ]
                        for n in [-19, 19]
                    ]
                )
                score = (
                    min(float(geo[idx]), 10)
                    * math.sqrt(min(length[idx], 85))
                    / (1 + bg * 0.16)
                )
                candidates.append(
                    [
                        x,
                        y,
                        math.degrees(math.atan2(*v[idx][::-1])) % 180,
                        length[idx],
                        side[idx],
                        geo[idx],
                        red[y, x],
                        bg,
                        score,
                        "ridge",
                    ]
                )
    # Compact objects rising above the local smoothed background.
    hp = ridge - cv2.GaussianBlur(ridge, (51, 51), 8)
    _labels, components, stats, _centres = cv2.connectedComponentsWithStats(
        np.uint8((hp > 1.8) & mask)
    )
    for n in np.where(
        (stats[:, 4] >= 22)
        & (stats[:, 4] <= 1600)
        & (stats[:, 2] < 95)
        & (stats[:, 3] < 95)
    )[0]:
        if n == 0:
            continue
        x, y, w, h, area = stats[n]
        if min(x, y, len(D) - x - w, len(D) - y - h) < 26:
            continue
        jj, ii = np.nonzero(components[y : y + h, x : x + w] == n)
        (i, j), (a, b), ang = cv2.minAreaRect(np.float32(np.column_stack((ii, jj))))
        if a < b:
            ang += 90
            a, b = b, a
        if a < 8 or b < 2 or a / b < 1.6 or a / b > 8:
            continue
        fill = min(1, area / ((a + 1) * (b + 1)))
        if fill < 0.38:
            continue
        xx, yy = int(round(x + i)), int(round(y + j))
        if not mask[yy, xx]:
            continue
        peak = np.percentile(hp[y + jj, x + ii], 75)
        if peak < 2.6:
            continue
        roi = np.s_[y - 20 : y + h + 20, x - 20 : x + w + 20]
        bg = np.median(rough[roi])
        neighbours = (hp[roi] > 1.8).sum() - area
        score = (
            peak * fill * math.sqrt(min(area, 210)) / (1 + bg * 0.25 + neighbours / 130)
        )
        candidates.append(
            [xx, yy, ang % 180, a, b, peak, red[yy, xx], bg, score, "object"]
        )
    kept = []
    for row in sorted(candidates, key=lambda z: -z[8]):
        x, y = row[:2]
        if any((x - r[0]) ** 2 + (y - r[1]) ** 2 < 45**2 for r in kept):
            continue
        if sum(z[-1] == row[-1] for z in kept) >= 12:
            continue
        kept.append([round(float(n), 2) for n in row[:-1]] + [row[-1]])
        if len(kept) == 24:
            break
    return dict(
        nonblank=int(valid.sum()),
        eligible=int(mask.sum()),
        raw=len(candidates),
        kept=kept,
    )
