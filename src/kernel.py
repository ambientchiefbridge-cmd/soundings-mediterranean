"""Geometry and water-weighted sampling shared with the Cyprus pilot."""

import cv2
import numpy as np


def geometry(size, flare):
    h = size * 0.75
    w = size
    # Define U in the image grid, origin is basin centre
    corners = np.float32(
        [
            [-w * (0.5 + flare), -h / 2],
            [-0.5 * w, h / 2],
            [0.5 * w, h / 2],
            [w * (0.5 + flare), -h / 2],
        ]
    )
    t = np.linspace(0.1, 0.9, 9, dtype="float32")
    outer = (
        corners[:-1, None, :] * (1 - t[None, :, None])
        + corners[1:, None, :] * t[None, :, None]
    )
    inset = outer.copy()
    inset[0, :, 0] += w * 0.23
    inset[1, :, 1] -= w * 0.23
    inset[2, :, 0] -= w * 0.23
    return corners, np.stack([outer, inset, 2 * outer - inset])


def proj(points, x, y, a):
    c = np.cos(a)
    s = np.sin(a)
    u, v = points[..., 0], points[..., 1]
    return x + c * u - s * v, y + s * u + c * v


def test(s, sea, x, y, a, w, flare, diag=False, *, both=True):
    _, p = geometry(w, flare)
    if not both:
        p = p[:2]
    X, Y = proj(
        p, x[:, None, None, None], y[:, None, None, None], a[:, None, None, None]
    )
    # integer nearest-neighbour samples from a lightly smoothed signal
    idx = np.rint(X).astype("int32") + s.shape[1] * np.rint(Y).astype("int32")
    keep = sea.ravel()[idx]
    pnt = s.ravel()[idx]
    # out-of-water pairs are discarded
    valid = keep[:, 0] & keep[:, 1]
    if both:
        valid &= keep[:, 2]
    diff = np.clip(pnt[:, 1] - pnt[:, 0], -180, 180)
    n = valid.sum(2)
    c = (diff * valid).sum(2) / np.maximum(n, 1)
    if both:
        diffout = np.clip(pnt[:, 2] - pnt[:, 0], -180, 180)
        cout = (diffout * valid).sum(2) / np.maximum(n, 1)
    # For each side take the weaker of the two mean contrasts.
    if both:
        c = np.minimum(c, cout)
    q = 0.5 * c.mean(1) + 0.5 * c.min(1)
    if both:
        q[c.min(1) <= 0] = -1000
    q[n.min(1) < 7] = -1000
    if diag:
        return q, c, n
    return q


def angle(sea):
    z = cv2.GaussianBlur(sea.astype("float32"), (0, 0), 15)
    return np.arctan2(-cv2.Sobel(z, -1, 1, 0), cv2.Sobel(z, -1, 0, 1))


def smooth(s, sea):
    mask = sea.astype("float32")
    return cv2.GaussianBlur(s * mask, (5, 5), 0.8) / cv2.GaussianBlur(
        mask + 0.0001, (5, 5), 0.8
    )
