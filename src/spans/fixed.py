"""Keep the selected station coordinates fixed across additional image services."""

import math

import numpy as np

from .plan import data, rows, save
from .testbed import contrast, raster, years

series = [str(i) for i in range(2017, 2025)]


def selected(q):
    return int(q["joint_pass"]) or (q["id"], q["band"], q["sign"]) == ("J048", "0", "1")


def observations(img, row, relaxed=False):
    k = row["id"]
    length = int(math.hypot(int(row["dx"]), int(row["dy"])))
    for y in years:
        yield y, raster(img / f"{k}-{y}.jpg", row, length)
    for v in rows(data / "context.csv"):
        y = v["series"]
        if v["id"] == k and y in series and float(v["std"]) > 0:
            yield y, raster(img / f"{k}-{y}.jpg", row, length, v, relaxed)


def measure(q, frames):
    w, sign, x, a, b = [int(q[k]) for k in ("flank", "sign", "along", "side0", "side1")]
    u = x + np.arange(17) * 3
    v = 160 + np.rint(np.linspace(a, b, 17)).astype(int)
    shifts = np.array(
        [0]
        + [
            d
            for d in range(-120, 121, 4)
            if abs(d) >= 32 and min(v) + d >= w and max(v) + d <= 320 - w
        ]
    )
    vs = v[None, :] + shifts[:, None]
    counts = {}
    joint = []
    for y, f in frames.items():
        diff = contrast(f, u, vs, w, sign)
        if np.isfinite(diff[0]).sum() >= 13:
            joint.append(diff)
            counts[y] = int((diff[0] > 2).sum())
        elif y in years:
            raise ValueError("Original test strip has too few visible stations")
    m = np.minimum.reduce(joint)
    usable = np.isfinite(m).sum(axis=1)
    support = (m > 2).sum(axis=1)
    other = support[1:][usable[1:] >= 13]
    if int((np.minimum.reduce(joint[:3])[0] > 2).sum()) != int(q["common"]):
        raise ValueError("Fixed stations disagree with discovery table")
    return [
        q["id"],
        q["band"],
        q["sign"],
        q["common"],
        len(joint),
        usable[0],
        support[0],
        len(shifts) - 1,
        len(other),
        int((other >= 13).sum()),
        max(other, default=""),
        *[counts.get(y, "") for y in series],
    ]


def run(img, out):
    peaks = [q for q in rows(out / "scores.csv") if selected(q)]
    results = []
    for r in rows(out / "routes.csv"):
        hits = [q for q in peaks if r["id"] == q["id"]]
        if hits:
            for relaxed in [False, True]:
                frames = dict(observations(img, r, relaxed))
                for q in hits:
                    results.append(
                        ["red cutoff" if relaxed else "blue-green", *measure(q, frames)]
                    )
    save(
        out / "fixed.csv",
        [
            "extra_mask",
            "id",
            "band",
            "sign",
            "common",
            "products",
            "usable",
            "support",
            "shifts",
            "visible",
            "pass",
            "max",
            *series,
        ],
        results,
    )
