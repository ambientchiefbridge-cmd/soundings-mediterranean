"""Sensitivity of class-7 overlap to spatial clustering. Cannot date structures."""

import numpy as np
from replay import load


def cluster(groups):
    a = sorted(set(groups))
    tab = np.array(
        [[sum(x for x, g in zip(diff, groups) if g == k), groups.count(k)] for k in a]
    )
    rng = np.random.default_rng(1345)
    b = tab[rng.integers(0, len(a), size=(20000, len(a)))].sum(1)
    print(
        len(a),
        "clusters, percentile interval in percentage points",
        np.percentile(100 * b[:, 0] / b[:, 1], [2.5, 97.5]),
    )
    z = tab.sum(0) - tab
    print("leave one out", min(100 * z[:, 0] / z[:, 1]), max(100 * z[:, 0] / z[:, 1]))


if __name__ == "__main__":
    q = [a for a in load("controls") if int(a["controls"]) >= 16]
    diff = [int(a["inside"]) - int(a["covered"]) / int(a["controls"]) for a in q]
    print(len(q), "detections, difference in percentage points", 100 * np.mean(diff))
    cluster([a["id"][:4] for a in q])
    cluster([a["id"][:2] for a in q])
