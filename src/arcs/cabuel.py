"""Check whether the pooled Cap Estel profile is shared by individual lidar acquisition days."""

import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from rings import ref, root, rows, scan

# rings adds the earlier survey modules to the import path.
# isort: split
from coasts import replay
from pyproj import Transformer
from shapely import LineString, Point


def run(folder, dest):
    row = next(a for a in rows(root / "channels/new/follow.csv") if a["id"] == "B")
    f = folder / row["points"]
    p = np.loadtxt(f)
    assert p.shape == (236801, 6)
    t = np.deg2rad(float(row["bearing"]))
    x = p[:, 0] - int(row["X"])
    y = p[:, 1] - int(row["Y"])
    u = x * np.cos(t) + y * np.sin(t) - int(row["radius"])
    v = y * np.cos(t) - x * np.sin(t)
    use = (abs(v) <= 9) & (u > 2) & (u < 46) & np.isin(p[:, 3], [20, 30])
    # Shom 2015 content specification pp. 10–11. No leap second within these June 2012 flights.
    days = (p[:, 5] + 1315964785) // 86400
    out = []
    byday = []
    for day in sorted(set(days[use])):
        name = datetime.fromtimestamp(day * 86400, UTC).date().isoformat()
        for code in (0, 20, 30):
            k = use & (days == day)
            if code:
                k &= p[:, 3] == code
            if not k.any():
                continue
            out.append(
                [
                    name,
                    code or "both",
                    int(k.sum()),
                    int(p[k, 5].min()),
                    int(p[k, 5].max()),
                ]
            )
            for lo, hi in [(2, 14), (14, 34), (34, 46)]:
                mask = k & (u >= lo) & (u < hi)
                bins = [mask & (np.abs(v - w) <= 1.75) for w in (-7, 0, 7)]
                n = [int(b.sum()) for b in bins]
                # Fit a common longitudinal slope and a separate intercept in each band.
                # Also retain more conservative nearest-neighbour pairs with similar along-track distance.
                delta = slope = ""
                if min(n) >= 3:
                    d = np.concatenate([u[b] for b in bins])
                    z = np.concatenate([p[b, 2] for b in bins])
                    A = np.column_stack(
                        [d - np.mean(d), np.repeat(np.eye(3), n, axis=0)]
                    )
                    c = np.linalg.lstsq(A, z, rcond=None)[0]
                    slope = round(float(c[0]), 4)
                    delta = round(float(c[2] - max(c[1], c[3])), 3)
                comparable = []
                for i in np.flatnonzero(bins[1]):
                    sides = [b & (abs(u - u[i]) <= 1.5) for b in (bins[0], bins[2])]
                    if all(b.any() for b in sides):
                        comparable.append(
                            p[i, 2] - max(np.median(p[b, 2]) for b in sides)
                        )
                med = round(float(np.median(comparable)), 3) if comparable else ""
                byday.append(
                    [
                        name,
                        code or "both",
                        lo,
                        hi,
                        *n,
                        slope,
                        delta,
                        len(comparable),
                        med,
                    ]
                )
    scan.write(dest / "days.csv", "day class count first_gps last_gps", out)
    scan.write(
        dest / "cabuel.csv",
        "day class from_m to_m n_minus n_axis n_plus slope adjusted_rise_m matched_axis local_median_m",
        byday,
    )
    project = Transformer.from_crs(4326, 2154, always_xy=True)
    segment = LineString(
        [
            (int(row["X"]) + d * np.cos(t), int(row["Y"]) + d * np.sin(t))
            for d in (20, 60)
        ]
    )
    pins = []
    for label, lon, lat, url in [
        ("PADI", 7.37346, 43.71789, "https://www.padi.com/dive-site/france/cap-estel/"),
        ("ZPlongée", 7.375, 43 + 43 / 60, "https://zplongee.fr/spot/326/cap-estel-eze"),
        (
            "Sports directory",
            7.37828,
            43.71836,
            "https://www.cartes-2-france.com/sport/E001I060590009/cap-estel-pointe-cabuel.php",
        ),
    ]:
        x, y = project.transform(lon, lat)
        pins.append(
            [
                label,
                lon,
                round(lat, 8),
                round(x, 1),
                round(y, 1),
                round(Point(x, y).distance(segment), 1),
                url,
            ]
        )
    scan.write(
        dest / "pins.csv", "label longitude latitude X Y distance_to_line_m url", pins
    )


def restore(folder, network):
    replay.base = ref / "cabuel"
    replay.restore(folder, network)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
