"""Test the full projected width of the foreground rock after fitting the skyline."""

import sys
from pathlib import Path

import numpy as np
from rocks import outcrops

from strip import rows, save


def run(tiles, out):
    groups = outcrops(tiles)
    record = []
    for q in rows(out / "viewpoints.csv"):
        group = q["group"]
        poly = groups[group]
        pt = poly.buffer(int(q["buffer_m"])).exterior.interpolate(
            int(q["index"]) / 16, normalized=True
        )
        x, y = np.asarray(poly.exterior.coords).T[:2]
        delta = (
            np.degrees(np.arctan2(x - pt.x, y - pt.y)) - float(q["azimuth_deg"]) + 180
        ) % 360 - 180
        # Only the front hemisphere can be tested with either of these projections.
        theta = np.radians([min(delta), max(delta)])
        half = np.radians(float(q["width_deg"]) / 2)
        if np.max(np.abs(theta)) >= np.pi / 2:
            vals = ["", "", ""]
        else:
            offsets = (
                np.tan(theta) / np.tan(half)
                if q["lens"] == "rectilinear"
                else theta / half
            )
            u = 240 * (1 + offsets)
            vals = [*np.round(u, 1), round(float(np.max(np.abs(u - [75, 310]))), 1)]
        record.append(
            [
                *[
                    q[k]
                    for k in [
                        "group",
                        "buffer_m",
                        "index",
                        "lens",
                        "horizon",
                        "rmse_px",
                        "nearest_C34_m",
                        "nearest_C35_m",
                    ]
                ],
                *vals,
            ]
        )
    save(
        out / "span.csv",
        [
            "group",
            "buffer_m",
            "index",
            "lens",
            "horizon",
            "rmse_px",
            "nearest_C34_m",
            "nearest_C35_m",
            "left_col",
            "right_col",
            "max_edge_error_px",
        ],
        record,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
