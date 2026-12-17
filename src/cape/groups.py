"""Compare sets of three possible rings to translated copies of the very same pattern."""

from itertools import combinations

import cv2 as cv
import numpy as np
from rings import prep

from strip import save


def groups(pool):
    # Work within a frame and give every frame the same cap, including Palmavera.
    for triple in combinations(pool, 3):
        if len({r[6] for r in triple}) != 1:
            continue
        ds = []
        for a, b in combinations(triple, 2):
            d = np.hypot(a[3] - b[3], a[4] - b[4]) * 0.5
            if d < 0.95 * (a[5] + b[5]) or d > 30:
                break
            ds.append(d)
        if len(ds) == 3:
            score = min(q[0] for q in triple)
            yield (score, sum(q[0] for q in triple), triple)


def shortlist(found):
    pool = []
    for q in found:
        if min(q[7:]) + max(q[7:]) < 25:
            continue
        if q[5] < 3 or q[1] < 17:
            continue
        if any((a[3] - q[3]) ** 2 + (a[4] - q[4]) ** 2 < 12**2 for a in pool):
            continue
        pool.append(q)
        if len(pool) == 65:
            break
    return pool


def search(found):
    pool = shortlist(found)
    options = sorted(groups(pool), reverse=True)
    return len(pool), len(options), options[0][2] if options else None


def eval_group(images, marks, translations):
    # Apply exactly one translation per triple and date. Preserve orientation and scale.
    offsets = np.array(
        [(x, y) for x in range(-3, 4) for y in range(-3, 4) if x * x + y * y <= 9]
    )
    shift = translations[:, None] + offsets
    totals = []
    for q in marks:
        _, _, _, x, y, r, sign, *_ = q
        t = np.arange(36) * np.pi / 18
        rad = 2 * (r + np.array([-1.5, 0, 1.5])[:, None])
        u = x + shift[:, :, 0, None, None] + rad * np.cos(t)
        v = y + shift[:, :, 1, None, None] + rad * np.sin(t)
        values = (
            np.array(
                [
                    cv.remap(
                        z,
                        u.reshape(-1, 36).astype("float32"),
                        v.reshape(-1, 36).astype("float32"),
                        cv.INTER_LINEAR,
                    ).reshape(u.shape)
                    for z in images
                ]
            )
            * sign
        )
        totals.append(
            (
                values[:, :, :, 1, :]
                > np.maximum(values[:, :, :, 0, :], values[:, :, :, 2, :])
            ).sum(-1)
        )
    votes = np.stack(totals, axis=-1)
    strength = votes.min(-1) * 200 + votes.sum(-1)
    idx = np.argmax(strength, axis=-1)
    best = np.take_along_axis(votes, idx[:, :, None, None], axis=2)[:, :, 0, :]
    return np.min(best, axis=(0, 2)), best[:, 0], offsets[idx[:, 0]]


def check(cache, k, n, mask, found):
    size, tries, triple = search(found)
    if not triple:
        return [k, size, tries] + [""] * 8, []
    ctl = k == "Palmavera"
    images, _ = prep(
        cache / ("land" if ctl else "img"), k, ["16", "13" if ctl else "25"], n
    )
    mask = mask.copy()
    if ctl:
        mask[:] = True
    w, h = (40, 16) if ctl else (104, 53)
    mask[n // 2 - h : n // 2 + h, n // 2 - w : n // 2 + w] = False
    translations = [(0, 0)]
    for d in (25, 35, 45):
        for t in np.arange(24) * np.pi / 12:
            dx, dy = round(2 * d * np.cos(t)), round(2 * d * np.sin(t))
            if all(
                25 <= q[3] + dx < n - 25
                and 25 <= q[4] + dy < n - 25
                and mask[q[4] + dy, q[3] + dx]
                for q in triple
            ):
                translations.append((dx, dy))
    worst, best, delta = eval_group(images, triple, np.asarray(translations))
    return [
        k,
        size,
        tries,
        int(worst[0]),
        len(worst) - 1,
        int((worst[1:] >= worst[0]).sum()),
        *list((delta * 0.5).ravel()),
        triple[0][6],
    ], [
        [k, i + 1, q[3], q[4], q[5], q[1], best[0, i], best[1, i]]
        for i, q in enumerate(triple)
    ]


def write(out, results):
    save(
        out / "groups.csv",
        [
            "id",
            "pool",
            "triples",
            "weakest_of_six",
            "translations",
            "tied_or_better",
            "right16",
            "down16",
            "right_other",
            "down_other",
            "sign",
        ],
        [s for s, m in results],
    )
    save(
        out / "members.csv",
        [
            "id",
            "member",
            "column",
            "row",
            "radius",
            "screen_rays",
            "rays16",
            "rays_other",
        ],
        [v for s, m in results for v in m],
    )
