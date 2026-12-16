"""Follow the five selected directions to dry ground, using the original source returns as another check."""

import sys
from pathlib import Path

import numpy as np
from paths import gridmap, rows, scan, window


def run(folder, dest):
    by = gridmap(dest)
    out = []
    profiles = []
    ordered = [
        t
        for t in rows(dest / "directions.csv")
        if t["complete"] == "1" and t["distance_to_dry_from_rim"]
    ]
    for i, t in enumerate(ordered):
        tag = chr(65 + i)
        x, y, r, b, limit = [
            int(t[h]) for h in ("X", "Y", "radius", "angle", "distance_to_dry_from_rim")
        ]
        z = window(by, folder, x, y, 180)
        theta = np.deg2rad(b)
        c, s = np.cos(theta), np.sin(theta)
        file = next(
            a
            for a in rows(dest / "platforms.csv")
            if int(a["X"]) == x and int(a["Y"]) == y and int(a["radius"]) == r
        )
        pts = folder / file["file"].replace("_MNT_", "_PTS_").replace(".asc", ".xyz")
        cloud = np.loadtxt(pts, encoding="utf-8-sig", usecols=(0, 1, 2))
        dx = cloud[:, 0] - x
        dy = cloud[:, 1] - y
        near = (abs(dx) < 155) & (abs(dy) < 155)
        u = (dx * c + dy * s)[near] - r
        v = (dy * c - dx * s)[near]
        elevation = cloud[near, 2]
        vs = []
        ps = []
        for d in range(4, limit - 3, 4):
            w = np.array([-8, -6, -1, 0, 1, 6, 8])
            q = z[
                np.rint(180 - s * (d + r) - c * w).astype(int),
                np.rint(180 + c * (d + r) - s * w).astype(int),
            ]
            rise = (
                None
                if min(q) < -25
                else round(
                    float(np.mean(q[2:5]) - max(np.mean(q[:2]), np.mean(q[5:]))), 3
                )
            )
            vs.append(rise)
            bands = [
                elevation[(abs(u - d) < 2) & (abs(v - w) <= 1.75)] for w in (-7, 0, 7)
            ]
            n = [len(a) for a in bands]
            med = [round(float(np.median(a)), 3) if len(a) else "" for a in bands]
            lift = round(med[1] - max(med[0], med[2]), 3) if min(n) >= 2 else None
            ps.append(lift)
            profiles.append([tag, d, round(float(q[3]), 2), rise, *n, *med, lift])
        counts = []
        for m in (vs, ps):
            yes = [a for a in m if a is not None]
            counts.extend(
                [
                    len(yes),
                    sum(a > 0.12 for a in yes),
                    round(float(np.median(yes)), 3) if yes else "",
                ]
            )
        out.append(
            [
                tag,
                x,
                y,
                file["lon"],
                file["lat"],
                r,
                file["z"],
                b,
                limit,
                len(vs),
                *counts,
                pts.name,
            ]
        )
    scan.write(
        dest / "cross_sections.csv",
        "id from_rim_m centre_z grid_rise n_minus n_axis n_plus z_minus z_axis z_plus source_rise",
        profiles,
    )
    scan.write(
        dest / "follow.csv",
        "id X Y lon lat radius z bearing distance_from_rim sections grid_available grid_raised grid_median source_available source_raised source_median points",
        out,
    )
    print([r[:1] + r[8:-1] for r in out])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
