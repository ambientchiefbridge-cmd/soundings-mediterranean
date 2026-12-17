"""Translate a fixed template across nearby water without optimizing it again."""

import numpy as np

from .neck import neck, rim

head = [
    "id",
    "column",
    "row",
    "observed",
    "tried",
    "matched",
    "median",
    "max",
    "at_least_observed",
    "at_least_reference",
]


def shifted(a, b, k, x, y, observed, r=0, angle=0, measure=None, wide=False):
    # Three distances and 32 azimuths in the same window.
    radius = np.repeat([2, 3, 4], 32) * (r or 15)
    theta = np.tile(np.arange(32) * np.pi / 16, 3)
    X = np.rint(x + radius * np.cos(theta)).astype(int)
    Y = np.rint(y + radius * np.sin(theta)).astype(int)
    if wide:
        Y, X = np.mgrid[121:1320:2, 121:1320:2]
        far = (X - x) ** 2 + (Y - y) ** 2 >= (2 * r) ** 2
        X, Y = X[far], Y[far]
    tried = len(X)
    pad = max(120, 2 * (int(r * 1.34) + 2))
    keep = (X >= pad) & (Y >= pad) & (X < 1440 - pad) & (Y < 1440 - pad)
    X, Y = X[keep], Y[keep]
    d = a[2]
    keep = a[1][Y, X] & b[1][Y, X] & (np.abs(d[Y, X] - d[y, x]) <= 15)
    keep &= (
        ((d[Y, X] > 1.13 * r) & (d[Y, X] < 2.65 * r))
        if r
        else ((d[Y, X] >= 12) & (d[Y, X] <= 150))
    )
    X, Y = X[keep], Y[keep]
    if r:
        A = np.full(X.shape, angle)
        _, tip = neck(*a, X, Y, r, A)
        wet = a[1] & b[1]
        flat = np.zeros((1, 1), dtype="float32")
        dummy = np.broadcast_to(flat, wet.shape)
        ok = (
            (tip <= 8)
            & ((rim(dummy, wet, X, Y, r) == 0).sum(1) >= 7)
            & ((neck(dummy, wet, d, X, Y, r, A)[0] == 0).sum(1) >= 3)
        )
        s = np.minimum(rim(*a[:2], X, Y, r), rim(*b[:2], X, Y, r))
        t = np.minimum(neck(*a, X, Y, r, A)[0], neck(*b, X, Y, r, A)[0])
        vals = ((s > 2).sum(1) * (t > 2).sum(1))[ok]
        threshold = 75
    else:
        both = np.minimum(measure(a, X, Y), measure(b, X, Y))
        wet = a[1] & b[1]
        blank = np.broadcast_to(np.float32(0), wet.shape)
        ok = (measure((blank, wet, d), X, Y) == 0).sum(1) >= 16
        vals = (both[ok] > 2).sum(1)
        threshold = 22
    best = (
        [int(X[ok][np.argmax(vals)]), int(Y[ok][np.argmax(vals)])]
        if wide and len(vals)
        else ["", ""]
    )
    return [
        k,
        x,
        y,
        observed,
        tried,
        len(vals),
        float(np.median(vals)) if len(vals) else "",
        int(vals.max()) if len(vals) else "",
        int((vals >= observed).sum()),
        int((vals >= threshold).sum()),
        *(best if wide else []),
    ]
