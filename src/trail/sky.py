"""Explore skyline ambiguity for the surface glimpse in Roberto Frau's video."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
import rasterio
from lag import base
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.warp import reproject

sys.path.insert(0, str(base / "src/cape"))
from ground import read

from strip import rows, save

url = "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N39_00_E009_00_DEM/Copernicus_DSM_COG_10_N39_00_E009_00_DEM.tif"


def surfaces(tiles, dem):
    a = np.full((6000, 6000), -2.0, "float32")
    for s in rows(base / "data/cape/lidar.csv"):
        if s["zone"] != "ferrato":
            continue
        x, y, z = read(tiles / (s["tile"] + "-dtm.zip"))
        j, i = y - 4350000, x - 550000
        u, v = max(-j, 0), max(-i, 0)
        dst = a[u + j : j + len(z), v + i : i + z.shape[1]]
        src = z[u : u + len(dst), v : v + dst.shape[1]]
        np.fmax(src, dst, out=dst)
    b = np.zeros((2800, 2800), "float32")
    with rasterio.open(dem) as f:
        reproject(
            rasterio.band(f, 1),
            b,
            dst_crs="EPSG:7791",
            dst_transform=from_origin(512000, 4394000, 30, 30),
            resampling=Resampling.bilinear,
        )
    return a, b


def profile(x, y, rasters):
    a, b = rasters
    t = np.radians(np.arange(720)[:, None] / 2)

    def ray(d):
        return np.float32(x + d * np.sin(t)), np.float32(y + d * np.cos(t))

    d = np.arange(25, 1701, 2)[None, :]
    xx, yy = ray(d)
    z = cv.remap(a, xx - 550000, yy - 4350000, cv.INTER_LINEAR, borderValue=-2)
    near = np.max(np.where(z >= 1.7, (z - 0.25) / d, 0), axis=1)
    d = np.arange(1300, 40001, 30)[None, :]
    xx, yy = ray(d)
    v = cv.remap(
        b,
        (xx - 512000) / 30 - 0.5,
        (4394000 - yy) / 30 - 0.5,
        cv.INTER_LINEAR,
        borderValue=-2,
    )
    far = np.max((v - 0.25 - d * d / 12742000) / d, axis=1)
    return np.maximum(near, far), near, far


sites = [
    ("Figu west", 553624, 4351036),
    ("Figu middle", 553654, 4351067),
    ("Figu east", 554067, 4351078),
    ("Figu outer", 554110, 4351168),
    ("Ilixi beach", 552801, 4351613),
    ("Ilixi east", 553140, 4351557),
    ("Cape east", 554260, 4350933),
]
# Hand readings in pixels on the publicly available 480 x 360 preview, black bars included.
left = [
    (2, 160),
    (20, 159),
    (42, 160),
    (65, 157),
    (84, 159),
    (101, 163),
    (122, 164),
    (137, 165),
]
right = [
    (315, 180),
    (334, 179),
    (350, 176),
    (371, 178),
    (390, 177),
    (410, 170),
    (425, 172),
    (440, 170),
    (458, 168),
    (477, 170),
]


def fit(profile, mode, free, bearing=None, edges=None):
    x, y = np.array(left + right).T
    dx = x - 240
    scores = []
    stricter = []
    angles = np.arange(0, 360, 0.5)[:, None]
    for fov in range(60, 131, 2):
        half = np.radians(fov / 2)
        if mode == "rectilinear":
            f = 240 / np.tan(half)
            phi = np.arctan(dx / f)
            dist = np.hypot(dx, f)
        else:
            f = 240 / half
            phi = dx / f
            dist = dx / np.sin(phi)
        idx = np.round(2 * (angles + np.degrees(phi))).astype(int) % 720
        residual = y + profile[idx] * dist
        slope = np.clip(
            np.sum((residual - residual.mean(1)[:, None]) * dx, axis=1)
            / np.sum((dx - dx.mean()) ** 2),
            -0.046 if free else -0.035,
            -0.012 if free else -0.02,
        )
        h0 = np.clip(
            residual.mean(1) - dx.mean() * slope,
            185 if free else 187,
            195 if free else 191,
        )
        err = residual - h0[:, None] - slope[:, None] * dx
        rmse = np.sqrt(np.mean(err**2, axis=1))
        if bearing is not None:
            # Observed outcrop is left of centre and covers columns about 80 to 310.
            offsets = (
                np.degrees(np.arctan(np.array([-160, 70]) / f))
                if mode == "rectilinear"
                else np.degrees(np.array([-160, 70]) / f)
            )
            delta = (bearing - angles[:, 0] + 180) % 360 - 180
            rmse[(delta < offsets[0]) | (delta > offsets[1])] = np.inf
        j = np.argmin(rmse)
        scores.append((float(rmse[j]), fov, angles[j, 0], h0[j], slope[j], err[j]))
        if edges is not None:
            theta = np.radians((edges[None, :] - angles + 180) % 360 - 180)
            plausible = (np.abs(theta) < np.pi / 2).all(axis=1)
            cols = 240 + f * (np.tan(theta) if mode == "rectilinear" else theta)
            match = (
                plausible
                & (np.abs(cols - [75, 310]) <= 30).all(axis=1)
                & np.isfinite(rmse)
            )
            if match.any():
                j = np.argmin(np.where(match, rmse, np.inf))
                stricter.append(
                    (float(rmse[j]), fov, angles[j, 0], h0[j], slope[j], *cols[j])
                )
    winner = min(scores, key=lambda q: q[0])
    if edges is None:
        return winner
    return winner, min(stricter, default=None, key=lambda q: q[0])


def run(tiles, dem, out):
    rasters = surfaces(tiles, dem)
    vals = []
    curves = []
    for k, x, y in sites:
        v, _near, _far = profile(x, y, rasters)
        for mode in ["rectilinear", "equidistant"]:
            for free in [False, True]:
                rmse, fov, az, h0, roll, err = fit(v, mode, free)
                vals.append(
                    [
                        k,
                        x,
                        y,
                        mode,
                        "wide" if free else "base",
                        round(rmse, 2),
                        fov,
                        az,
                        round(float(h0), 2),
                        round(float(roll), 4),
                    ]
                )
                for (j, t), e in zip(left + right, err, strict=True):
                    curves.append(
                        [
                            k,
                            mode,
                            "wide" if free else "base",
                            j,
                            t,
                            round(float(t - e), 2),
                        ]
                    )
        print(k, [(a[5], a[6], a[7]) for a in vals[-4:]], flush=True)
    save(
        out / "skyline.csv",
        [
            "view",
            "X",
            "Y",
            "lens",
            "horizon",
            "rmse_px",
            "width_deg",
            "azimuth_deg",
            "centre_row",
            "slope",
        ],
        vals,
    )
    save(
        out / "curves.csv",
        ["view", "lens", "horizon", "col", "row", "model_row"],
        curves,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
