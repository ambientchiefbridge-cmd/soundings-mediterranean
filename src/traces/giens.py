"""Conditional search around the 1997 Giens coring transect. No recovery fix is known."""

from pathlib import Path
import sys
import cv2 as cv, numpy as np, shapely as sh
from shapely.geometry import shape, box
from scipy.spatial import cKDTree
from pyproj import Transformer

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "banks"))
from terrain import mosaic
from search import pairs, scan
from ofb import get, urls

west, north = 954500, 6224800
width, height = 1100, 3000
fixes = [
    ("Tombolo", 3.711, 7.930, 75, 75),
    ("Tholos", 3.708, 7.797, 130, 300),
    ("Clovis", 3.745, 7.839, 300, 130),
]


def load(tiles, folder):
    folder.mkdir(exist_ok=True, parents=True)
    z = mosaic(tiles, west, north, width, height)
    mode = np.zeros(z.shape, "uint8")
    points = []
    for item in urls():
        if item[0] != "West" or not item[1].endswith(
            ("observations_aamp_pt", "biocenose_aamp_pol")
        ):
            continue
        for f in get(item, folder):
            p = f["properties"]
            g = shape(f["geometry"])
            if not g.intersects(box(west, north - height, west + width, north)):
                continue
            if g.geom_type == "Point":
                if "Sable" in p["obs_subst"]:
                    points.append((p["station"], g.x, g.y))
                continue
            key = p["cod_ch2004"]
            code = {"1110-7": 1, "1110-6": 2, "1110-5": 2, "1120-1": 3}.get(
                key, 4 if "dead" in p["lib_eunis"] else 0
            )
            if not code:
                continue
            a, b, c, d = g.bounds
            i, j = max(0, int(north - d)), min(height, int(north - b) + 1)
            k, l = max(0, int(a - west)), min(width, int(c - west) + 1)
            sh.prepare(g)
            mode[i:j, k:l][
                sh.contains_xy(
                    g, west + np.arange(k, l), north - np.arange(i, j)[:, None]
                )
            ] = code
    return z, mode, points


def relief(s, r):
    # Require both opposed ends to be higher than the centre. Ignore gaps and land.
    i, j = np.nonzero((s < -4) & (s > -6))
    votes = np.zeros(s.shape, "uint8")
    for t in np.arange(8) * np.pi / 8:
        di, dj = np.rint(r * np.array([np.sin(t), np.cos(t)])).astype(int)
        ok = (
            (i >= abs(di))
            & (i < height - abs(di))
            & (j >= abs(dj))
            & (j < width - abs(dj))
        )
        y, x = i[ok], j[ok]
        a, b = s[y - di, x - dj], s[y + di, x + dj]
        votes[y, x] += (np.minimum(a, b) > s[y, x] + 0.15) & (np.maximum(a, b) < 0)
    return votes


def search(z, mode, points, dest):
    dest.mkdir(exist_ok=True, parents=True)
    s = cv.medianBlur(z, 5)
    shore = (s >= -0.3).argmax(axis=1)
    ci = np.arange(height)
    coast = cKDTree(np.c_[west + shore, north - ci])
    cores = []
    for epsg in (4326, 4230, 4275):
        project = Transformer.from_crs(epsg, 2154, always_xy=True)
        for name, lat, lon, dist, alt in fixes:
            x, y = project.transform(6 + lon / 60, 43 + lat / 60)
            i, j = round(north - y), round(x - west)
            off = coast.query([x, y])[0] * np.sign(shore[i] - j)
            cores.append(
                [
                    epsg,
                    name,
                    lat,
                    lon,
                    round(x, 2),
                    round(y, 2),
                    round(float(z[i, j]), 2),
                    round(off, 1),
                    dist,
                    alt,
                ]
            )
    scan.write(
        dest / "cores.csv",
        "scenario_epsg core minutes_N minutes_E X Y z shore_signed_m text_m reordered_m",
        cores,
    )
    channel = shore[:, None] - np.arange(width)
    belt = (channel >= 30) & (channel <= 450)
    focus = (north - ci[:, None] > 6222750) & (north - ci[:, None] <= 6223450)
    grass = cv.distanceTransform(
        (mode != 3).astype("uint8"), cv.DIST_L2, cv.DIST_MASK_PRECISE
    )
    sand = (mode == 1) | (mode == 2)
    rows = []
    patches = []
    P = np.zeros(s.shape, "int32")
    for r in (10, 20, 40):
        votes = relief(s, r)
        for dz, near, kind in [
            (0.5, 25, "all"),
            (0.25, 25, "all"),
            (0.75, 25, "all"),
            (0.5, 10, "all"),
            (0.5, 25, "fine"),
        ]:
            hit = (
                belt
                & (np.abs(s + 5) <= dz)
                & (grass <= near)
                & (votes >= 4)
                & (sand if kind == "all" else mode == 2)
            )
            for key, area in [("core", focus), ("flanks", ~focus)]:
                m = hit & area
                n, labels, stats, _ = cv.connectedComponentsWithStats(
                    m.astype("uint8"), connectivity=8
                )
                keep = np.where(stats[:, 4] >= 20)[0]
                keep = keep[keep > 0]
                rows.append(
                    [
                        r,
                        dz,
                        near,
                        kind,
                        key,
                        int((belt & area & (s < -0.3) & (s > -50)).sum()),
                        int(m.sum()),
                        len(keep),
                        int(stats[keep, 4].sum()),
                    ]
                )
                if (r, dz, near, kind, key) != (20, 0.5, 25, "all", "core"):
                    continue
                for idx, label in enumerate(
                    sorted(keep, key=lambda a: -stats[a, 4]), 1
                ):
                    y, x = np.where(labels == label)
                    P[y, x] = idx
                    X = west + x
                    Y = north - y
                    q = np.argmin((X - X.mean()) ** 2 + (Y - Y.mean()) ** 2)
                    distance, station = min(
                        (np.hypot(X - u, Y - v).min(), st) for st, u, v in points
                    )
                    vals = s[y, x]
                    patches.append(
                        [
                            f"H{idx:02d}",
                            len(y),
                            X[q],
                            Y[q],
                            round(float(vals.min()), 2),
                            round(float(np.median(vals)), 2),
                            int((mode[y, x] == 2).sum()),
                            station,
                            round(distance, 1),
                        ]
                    )
    scan.write(
        dest / "sensitivity.csv",
        "radius_m tolerance_m grass_m sand zone wet_nodes suitable_nodes patches retained_nodes",
        rows,
    )
    scan.write(
        dest / "hollows.csv",
        "patch nodes sample_X sample_Y min_z median_z fine_nodes closest_sand_station edge_distance_m",
        patches,
    )
    # Work on a padded window. Shift z by a constant to extend the legacy detector's
    # crest envelope to -0.6 m. Restore absolute heights before summing or pairing.
    trim = 1250
    a = z[trim:2150]
    shifted = np.where((a < -0.20) & (a > -15), a - 2, -99999).astype("float32")
    out = []
    for row in scan.candidates(shifted):
        score, x, y = row[:3]
        row[5] = round(row[5] + 2, 3)
        i, j = round(y) + trim, round(x)
        if not focus[i, 0] or not 10 <= channel[i, j] <= 600:
            continue
        X, Y = round(west + x, 3), round(north - y - trim, 3)
        lon, lat = scan.to_wgs.transform(X, Y)
        out.append(
            ["Giens", f"G{len(out) + 1:03d}", X, Y, round(lon, 7), round(lat, 7), *row]
        )
    links = pairs(out)
    scan.write(
        dest / "crests.csv",
        "sector id X Y lon lat score col row length angle z prominence fraction both scatter slope",
        out,
    )
    scan.write(dest / "links.csv", "score type first second difference_deg", links)
    print("hollows, ridges, pairs", len(patches), len(out), len(links))
    return s, shore, P, cores, out


if __name__ == "__main__":
    tiles, folder, dest = map(Path, sys.argv[1:])
    search(*load(tiles, folder), dest)
