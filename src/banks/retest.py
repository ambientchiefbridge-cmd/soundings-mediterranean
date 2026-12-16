"""Point-cloud checks of selected 1 m raster alignments. No optimisation on the second sample."""

import sys, csv
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from search import scan


def band(points, x, y, theta, length):
    a = np.radians(theta)
    dx, dy = points[:, 0] - x, points[:, 1] - y
    along = dx * np.cos(a) + dy * np.sin(a)
    across = -dx * np.sin(a) + dy * np.cos(a)
    strip = abs(along) <= 0.45 * length
    groups = [points[strip & (abs(across - d) <= 1.5), 2] for d in (-4, 0, 4)]
    med = [round(float(np.median(b)), 3) if len(b) > 0 else "" for b in groups]
    sizes = [len(b) for b in groups]
    cap = round(med[1] - max(med[0], med[2]), 3) if min(sizes) >= 3 else ""
    return sizes + med + [cap]


def run(folder, dest):
    sources = defaultdict(list)
    for f in sorted(folder.glob("*.xyz")):
        if f.name.startswith(("LITTO3D_FRA_", "L3D-BATHY_FRA_")):
            sources["_".join(f.name.split("_")[2:4])].append(f)
    targets = defaultdict(list)
    for r in csv.DictReader((dest / "ridges.csv").open()):
        targets[r["id"][:9]].append(r)
    out = []
    controls = []
    for key in sorted(targets):
        region = "LR2011" if key.startswith("07") else "Giens_same_campaign"
        if region != "LR2011" and key not in ("0956_6219", "0957_6219"):
            continue
        cloud = []
        for f in sources[key]:
            # Each named source member appears only once in the flat directory.
            a = np.loadtxt(f, usecols=(0, 1, 2))
            cloud.append(a.reshape(-1, 3))
        if not cloud:
            for row in targets[key]:
                out.append([row["id"], region, 0, 0, 0, "", "", "", ""])
            continue
        points = np.concatenate(cloud)
        tree = cKDTree(points[:, :2])
        for r in targets[key]:
            x, y, angle, length = [float(r[k]) for k in ("X", "Y", "angle", "length")]
            local = points[tree.query_ball_point((x, y), 0.5 * length + 7)]
            out.append([r["id"], region, *band(local, x, y, angle, length)])
            if region == "LR2011":
                for d in (-45, -35, -25, -15, 15, 25, 35, 45):
                    a = x - d * np.sin(np.radians(angle))
                    b = y + d * np.cos(np.radians(angle))
                    p = points[tree.query_ball_point((a, b), 0.5 * length + 7)]
                    controls.append([r["id"], d, *band(p, a, b, angle, length)])
    scan.write(
        dest / "offsets.csv",
        "id offset_m n_left n_centre n_right left centre right above_higher_flank",
        controls,
    )
    matched = []
    for r in out:
        if r[1] != "LR2011" or r[-1] == "":
            continue
        values = [c[-1] for c in controls if c[0] == r[0] and c[-1] != ""]
        if not values:
            continue
        matched.append(
            [
                r[0],
                r[-1],
                len(values),
                round(float(np.median(values)), 3),
                sum(v > 0.15 for v in values),
                sum(v >= r[-1] for v in values),
            ]
        )
    scan.write(
        dest / "matched.csv",
        "id centre_advantage_m n_valid_offsets offset_median_m n_offsets_above_15cm n_offsets_at_least_centre",
        matched,
    )
    print(
        "matched, >15cm, offsets, control >15cm",
        len(matched),
        sum(r[1] > 0.15 for r in matched),
        sum(r[2] for r in matched),
        sum(r[4] for r in matched),
    )
    scan.write(
        dest / "retest.csv",
        "id source n_left n_centre n_right left centre right above_higher_flank",
        out,
    )
    for region in ("LR2011", "Giens_same_campaign"):
        rows = [r for r in out if r[1] == region]
        v = [r[-1] for r in rows if r[-1] != ""]
        print(
            region,
            "attempts, assessed, >5 cm, >15 cm",
            len(rows),
            len(v),
            sum(x > 0.05 for x in v),
            sum(x > 0.15 for x in v),
        )
        print(sorted([r for r in rows if r[-1] != ""], key=lambda r: -r[-1])[:3])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
