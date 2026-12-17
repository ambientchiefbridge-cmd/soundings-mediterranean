"""Vertical checks on inferred landmarks. No reconstruction of a Bronze Age coastline."""

import hashlib
import sys
import zipfile
from pathlib import Path

import numpy as np
import rasterio as rio
import requests
from bearings import acqua, lu, offset, other, summit, uv
from pyproj import Transformer
from selectors_coast import save

layer = "Copernicus_DSM_COG_10_N40_00_E008_00_DEM"
sources = [
    (
        "458110_22.zip",
        "https://webgis.regione.sardegna.it/scaricocartografiaETL/modelliDigitali/Fascia_costiera_2008_DTM1m/458110_22.ZIP",
    ),
    ("dem.tif", f"https://copernicus-dem-30m.s3.amazonaws.com/{layer}/{layer}.tif"),
]


def data(folder, out):
    records = []
    for key, url in sources:
        p = folder / key
        if not p.exists():
            r = requests.get(url, timeout=120)
            r.raise_for_status()
            assert r.content.startswith((b"PK", b"II", b"MM"))
            p.write_bytes(r.content)
        records.append([key, hashlib.sha256(p.read_bytes()).hexdigest(), url])
    save(out / "elevation.csv", ["file", "sha256", "url"], records)
    with zipfile.ZipFile(folder / "458110_22.zip") as z:
        a = np.loadtxt(z.open("458110_22_WGS.ASC"), skiprows=6, dtype="float32")
    assert a.shape == (1151, 1414)
    return a


def terrain(a, x, y):
    i = np.rint(4501240 - y).astype(int)
    j = np.rint(x - 430892).astype(int)
    assert np.all((i >= 0) & (j >= 0) & (i < 1151) & (j < 1414))
    return a[i, j].astype(float)


def sight(d, s, L, H, eye):
    # Chord between observer and distant point, relative to a spherical sea.
    return eye + (H - eye) * (s + d) / (L + d) - (s + d) * (L - s) / (2 * 6371000)


def run(folder, out):
    a = data(folder, out)
    from bearings import across, along, origin

    u, d = np.meshgrid(np.arange(-110, -79), np.arange(-20, 36))
    x, y = origin[:, None, None] + u * along[:, None, None] + d * across[:, None, None]
    z = terrain(a, x, y)
    save(
        out / "sea.csv",
        ["offset", "min", "mean", "max"],
        [
            [int(b), round(q.min(), 3), round(q.mean(), 3), round(q.max(), 3)]
            for b, q in zip(d[:, 0], z)
        ],
    )
    spots = []
    for name, p in [("Acqua Chiara", acqua), ("alternative", other), ("Lu Carru", lu)]:
        x, y = p
        r, c = np.mgrid[-6:7, -6:7]
        z = terrain(a, x + c, y + r)
        spots.append(
            [
                name,
                round(x, 2),
                round(y, 2),
                round(z[6, 6], 3),
                round(z.min(), 3),
                round(z.max(), 3),
            ]
        )
    save(
        out / "ground.csv",
        ["site", "grid_e", "grid_n", "cell_m", "min13", "max13"],
        spots,
    )
    ct = Transformer.from_crs(7791, 4326, always_xy=True)
    views = []
    thresholds = []
    profiles = []
    with rio.open(folder / "dem.tif") as dem:
        for anchor, p in [("municipal", acqua), ("alternative", other)]:
            ground = terrain(a, *p)
            for name, b in [("tower", lu), ("hill", summit)]:
                L = np.linalg.norm(b - p)
                unit = (b - p) / L
                d0 = float(np.hypot(uv(p)[0] + 95, uv(p)[1] - offset(p, b, -95)))
                s = np.arange(-210, int(L), dtype=float)
                x, y = p[:, None] + s * unit[:, None]
                z = np.array(
                    [q[0] for q in dem.sample(np.array(ct.transform(x, y)).T)],
                    dtype=float,
                )
                k = s <= 410
                z[k] = terrain(a, x[k], y[k])
                # Only compare intervening land. Drop the foreground footprint and distant summit neighbourhood.
                k = (np.abs(s) > 7) & (s < L - (100 if name == "hill" else 7)) & (z > 0)
                assert k.any()
                for h in [0] if name == "hill" else [4, 8, 12, 16]:
                    H = 442.0 if name == "hill" else terrain(a, *b) + h
                    for eye in [0, 1, 2, 3]:
                        for label, d in [
                            ("section", d0),
                            ("400", 400),
                            ("600", 600),
                            ("800", 800),
                            ("1200", 1200),
                        ]:
                            allowed = sight(d, 0, L, H, eye) - ground
                            residual = (sight(d, s, L, H, eye) - z)[k]
                            idx = residual.argmin()
                            views.append(
                                [
                                    anchor,
                                    name,
                                    h,
                                    eye,
                                    label,
                                    round(d, 2),
                                    round(allowed, 2),
                                    round(residual[idx], 2),
                                    int(s[k][idx]),
                                ]
                            )
                        ds = np.arange(212, 2001)
                        clearance = sight(ds, 0, L, H, eye) - ground
                        for height in [0, 4, 8, 12, 16]:
                            ok = ds[clearance >= height]
                            thresholds.append(
                                [
                                    anchor,
                                    name,
                                    h,
                                    eye,
                                    height,
                                    int(ok.min()) if len(ok) else "",
                                ]
                            )
                    if anchor == "municipal" and (h == 8 or name == "hill"):
                        for d in (d0, 400, 800):
                            for j in np.flatnonzero((s >= -130) & (s <= 70)):
                                profiles.append(
                                    [
                                        name,
                                        round(d, 2),
                                        int(s[j]),
                                        round(float(z[j]), 2),
                                        round(sight(d, s[j], L, H, 2), 2),
                                    ]
                                )
    save(
        out / "visibility.csv",
        [
            "anchor",
            "target",
            "rear_added_m",
            "eye_asl_m",
            "case",
            "distance_m",
            "max_foreground_m",
            "min_terrain_margin_m",
            "where_m",
        ],
        views,
    )
    save(
        out / "thresholds.csv",
        [
            "anchor",
            "target",
            "rear_added_m",
            "eye_asl_m",
            "foreground_added_m",
            "first_centre_clear_m",
        ],
        thresholds,
    )
    save(
        out / "rays.csv",
        ["target", "distance_m", "position_m", "ground_m", "ray_m"],
        profiles,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
