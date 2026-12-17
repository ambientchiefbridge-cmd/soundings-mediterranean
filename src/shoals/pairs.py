"""Keep search geometry fixed in a second photo series and compare with field observations."""

import csv
import hashlib
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree

from ..survey_tables import rows, save
from .baseline import head, shifted
from .neck import compare, neck, prepare, rim, search
from .plan import root

data = root / "data/shoals"
headers = [
    "rim",
    "connector",
    "contrast",
    "higher",
    "toward_land",
    "higher_land",
    "end_distance",
]


def stats(a, b, x, y, r, angle):
    X, Y, A = np.array([[x], [y], [angle]])
    rs = []
    ss = []
    for z, ok, d in [a, b]:
        rs.append(rim(z, ok, X, Y, r)[0])
        ss.append(neck(z, ok, d, X, Y, r, A)[0][0])
    rpass = int((np.min(rs, axis=0) > 2).sum())
    npass = int((np.min(ss, axis=0) > 2).sum())
    return [rpass, npass, rpass * npass]


def run(cache, tile, out):
    obs = (
        rows(data / "images.csv")
        + rows(data / "alternate.csv")
        + rows(data / "soline.csv")
    )

    def load(q):
        return prepare(
            cache / (q["id"] + "-" + q["series"] + ".jpg"),
            tile,
            int(q["X"]),
            int(q["Y"]),
            1440,
        )

    reference = []
    counts = []
    shifts = []
    control = next(q for q in obs if q["id"] == "Soline" and q["series"] == "2023")
    ca = load(control)
    fixed = search(ca, 1440, counts, "Soline")[0]
    _, i, j, r, ang, *_ = fixed
    for q in obs:
        if q["id"] != "Soline":
            continue
        a = load(q)
        free = search(a, 1440)
        if q["series"] == "2021":
            shifts.append(
                shifted(ca, a, "Soline", i, j, stats(ca, a, i, j, r, ang)[2], r, ang)
            )
        wins = [n + 1 for n, v in enumerate(free) if np.hypot(v[1] - i, v[2] - j) <= 25]
        reference.append(
            [
                q["series"],
                *free[0][1:5],
                wins[0] if wins else "",
                *compare(a, i, j, r, ang),
                *stats(ca, a, i, j, r, ang),
            ]
        )
    save(
        out / "reference.csv",
        [
            "series",
            "top_x",
            "top_y",
            "r",
            "angle",
            "rank_near",
            *headers,
            "same_rim",
            "same_connector",
            "product",
        ],
        reference,
    )
    summary = []
    marks = []
    for grid in rows(out / "grid.csv"):
        k = grid["id"]

        def pick(dates, key=k):
            return max(
                (q for q in obs if q["id"] == key and q["series"] in dates),
                key=lambda q: float(q["nonwhite"]),
            )

        first = pick(["2023", "2024"])
        last = pick(["2021", "2022"])
        a = load(first)
        b = load(last)
        hits = search(a, 1440, counts, k)
        n = np.s_[120:1320, 120:1320]

        def visible(layer, n=n):
            return layer[1][n] & (layer[2][n] <= 150)

        summary.append(
            [
                k,
                first["series"],
                last["series"],
                int(visible(a).sum()),
                int((visible(a) & visible(b)).sum()),
                len(hits),
            ]
        )
        for ix, (s, x, y, r, ang, *_) in enumerate(hits, 1):
            X, Y = int(grid["X"]) - 719.5 + x, int(grid["Y"]) + 719.5 - y
            shifts.append(
                shifted(
                    a, b, f"{k}_{ix:02d}", x, y, stats(a, b, x, y, r, ang)[2], r, ang
                )
            )
            marks.append(
                [
                    f"{k}_{ix:02d}",
                    X,
                    Y,
                    x,
                    y,
                    r,
                    ang,
                    s,
                    *compare(a, x, y, r, ang),
                    *compare(b, x, y, r, ang),
                    *stats(a, b, x, y, r, ang),
                ]
            )
    save(
        out / "areas.csv",
        ["id", "search", "check", "eligible_water", "both_water", "hits"],
        summary,
    )
    save(
        out / "marks.csv",
        [
            "id",
            "X",
            "Y",
            "column",
            "row",
            "radius_m",
            "angle",
            "score",
            *["search_" + k for k in headers],
            *["check_" + k for k in headers],
            "same_rim",
            "same_connector",
            "product",
        ],
        marks,
    )
    save(
        out / "placements.csv",
        [
            "id",
            "radius_m",
            "centres",
            "local_peaks",
            "collar_pass",
            "directions",
            "geometry_pass",
        ],
        counts,
    )
    save(out / "shifted.csv", head, shifts)
    print(len(marks), "marks")


def history(img, tile, out):
    """Follow up every 10-ray, five-station repeat with fixed geometry."""
    records = (
        rows(data / "images.csv")
        + rows(data / "alternate.csv")
        + rows(data / "older.csv")
        + rows(data / "soline.csv")
    )
    result = []
    wide = []
    ref = next(q for q in rows(out / "reference.csv") if q["series"] == "2023")
    controls = [
        {
            "id": "Soline",
            "column": ref["top_x"],
            "row": ref["top_y"],
            "radius_m": ref["r"],
            "angle": ref["angle"],
        }
    ]
    for q in rows(out / "marks.csv") + controls:
        if q["id"] != "Soline" and (
            int(q["same_rim"]) < 10 or int(q["same_connector"]) < 5
        ):
            continue
        key = q["id"].split("_")[0]
        chosen = next(
            (v for v in rows(out / "areas.csv") if v["id"] == key),
            {"search": "2023", "check": "2021"},
        )
        x, y, r, theta = (
            int(q["column"]),
            int(q["row"]),
            int(q["radius_m"]),
            float(q["angle"]),
        )
        rings = []
        lines = []
        for year in [chosen["search"], chosen["check"], "2014-2016", "lidar", "2011"]:
            v = next(v for v in records if v["id"] == key and v["series"] == year)
            a = prepare(img / f"{key}-{year}.jpg", tile, int(v["X"]), int(v["Y"]), 1440)
            X, Y, A = np.array([x]), np.array([y]), np.array([theta])
            if year == chosen["search"]:
                first = a
            if year == chosen["check"]:
                wide.append(
                    shifted(
                        first,
                        a,
                        q["id"],
                        x,
                        y,
                        stats(first, a, x, y, r, theta)[2],
                        r,
                        theta,
                        wide=True,
                    )
                )
            rings.append(rim(a[0], a[1], X, Y, r)[0] > 2)
            lines.append(neck(*a, X, Y, r, A)[0][0] > 2)
            # A flat signal distinguishes masked samples from genuine low contrasts.
            valid = neck(np.zeros_like(a[0]), a[1], a[2], X, Y, r, A)[0][0] == 0
            unmasked = neck(a[0], np.ones_like(a[1]), a[2], X, Y, r, A)[0][0] > 2
            result.append(
                [
                    q["id"],
                    year,
                    *compare(a, x, y, r, theta),
                    int(np.all(rings, axis=0).sum()),
                    int(np.all(lines, axis=0).sum()),
                    int(valid.sum()),
                    int(unmasked.sum()),
                ]
            )
    save(out / "wide_shifted.csv", [*head, "best_column", "best_row"], wide)
    save(
        out / "history.csv",
        [
            "id",
            "series",
            *headers,
            "cumulative_rim",
            "cumulative_connector",
            "usable_sections",
            "unmasked_positive",
        ],
        result,
    )


def field(folder, out):
    f = Transformer.from_crs(4326, 3765, always_xy=True)
    rr = []
    for s in rows(root / "data/prehistory/observations.csv"):
        p = folder / (s["url"].split("habitat_mapping_")[1] + ".zip")
        with zipfile.ZipFile(p) as z:
            raw = z.read("occurrence.txt")
        assert hashlib.sha256(raw).hexdigest() == s["sha256"]
        v = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter=chr(9)))
        tree = cKDTree(
            [
                f.transform(float(q["decimalLongitude"]), float(q["decimalLatitude"]))
                for q in v
            ]
        )
        for q in rows(out / "marks.csv") + [{"id": "O", "X": 437496, "Y": 4838808}]:
            dist, i = tree.query([float(q["X"]), float(q["Y"])])
            rr.append(
                [
                    q["id"],
                    s["method"],
                    round(float(dist), 1),
                    v[i]["occurrenceID"],
                    v[i]["scientificName"],
                    v[i]["verbatimDepth"],
                    v[i]["coordinateUncertaintyInMeters"],
                ]
            )
    save(
        out / "nearest.csv",
        ["id", "method", "metres", "record", "taxon", "depth", "uncertainty_m"],
        rr,
    )


if __name__ == "__main__":
    cache, tile, out = map(Path, sys.argv[1:4])
    run(cache, tile, out)
    field(tile.parent, out)
    history(cache, tile, out)
