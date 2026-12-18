"""Simple level scenarios on the modern continental shelf."""

import cv2 as cv
import numpy as np
from pyproj import Transformer
from scipy.io import netcdf_file
from scipy.ndimage import label

from ..survey_tables import save
from .plan import anchors, catalog, origin

to = Transformer.from_crs(4326, 32633, always_xy=True)


def load(p):
    with netcdf_file(p, mmap=False) as f:
        lat, lon, z, flag, n, cdi = [
            f.variables[k][:].copy()
            for k in [
                "latitude",
                "longitude",
                "elevation",
                "interpolation_flag",
                "value_count",
                "cdi_index",
            ]
        ]
    x, y = to.transform(*np.meshgrid(lon, lat))
    return x, y, z, flag, n, cdi


def ocean(z, level):
    ids, _ = label(z <= -level)
    return np.isin(ids, np.unique(ids[z <= -200]))


def distances(folder):
    places = {str(k): (x, y) for k, x, y, _ in catalog(folder) if k in anchors + [994]}
    places.update(Testa=to.transform(17.86609, 40.68630), Guaceto=(736700, 4510900))
    out = []
    for name, which in [
        ("shelf", ["Testa", "Guaceto", "508", "519", "520", "994", "970", "972"]),
        ("cape", ["106", "117", "121", "525"]),
        ("monopoli", ["329"]),
    ]:
        x, y, z, flag, n, cdi = load(folder / (name + ".nc"))
        for k in which:
            x0, y0 = places[k]
            d = np.hypot(x - x0, y - y0)
            bound = min(d[0].min(), d[-1].min(), d[:, 0].min(), d[:, -1].min())
            for level in (40, 60, 80, 110, 120, 130):
                mask = ocean(z, level)
                i, j = np.unravel_index(np.where(mask, d, np.inf).argmin(), z.shape)
                assert mask[i, j]
                near = mask & (d <= d[i, j] + 500)
                out.append(
                    [
                        k,
                        name,
                        level,
                        round(d[i, j]),
                        round(bound),
                        int(bound > d[i, j]),
                        round(float(z[i, j]), 2),
                        flag[i, j],
                        n[i, j],
                        cdi[i, j],
                        near.sum(),
                        (near & (flag == 0)).sum(),
                    ]
                )
    save(
        folder / "levels.csv",
        [
            "pu",
            "sheet",
            "level",
            "distance_m",
            "edge_m",
            "interior",
            "z_m",
            "flag",
            "values",
            "cdi",
            "near",
            "near_flag0",
        ],
        out,
    )


def water(a):
    b, g, r = cv.split(a.astype("int16"))
    return (b > r + 12) & (g > r + 9) & (r < 135)


def shifts(x, y, step):
    return [(x, y)] + [
        (x + round(step * np.cos(a)), y + round(step * np.sin(a)))
        for a in np.arange(8) * np.pi / 4
    ]


def circles(mask, x, y, radius=12):
    s = mask[y - radius : y + radius + 1, x - radius : x + radius + 1]
    if s.shape != (radius * 2 + 1,) * 2:
        raise ValueError("Incomplete window")
    v = np.arange(-radius, radius + 1) ** 2
    return round(100 * s[v + v[:, None] <= radius**2].mean())


def distance_to_water(masks):
    # A patch needs 80% water-like pixels in a 12 m square, in two or more years.
    ok = sum(
        (
            cv.boxFilter(m.astype("uint8"), cv.CV_16U, (25, 25), normalize=False) >= 500
        ).astype("uint8")
        for m in masks
    )
    if np.all(ok < 2):
        return np.full(ok.shape, np.inf)
    return (
        cv.distanceTransform((ok < 2).astype("uint8"), cv.DIST_L2, cv.DIST_MASK_PRECISE)
        * 0.5
    )


def neighbors(folder):
    caves = catalog(folder)
    refs = {k: (x, y) for k, x, y, _ in caves if k in anchors}
    pairs = {}
    for k, x, y, _ in caves:
        if k in refs:
            continue
        dis, ref = min((np.hypot(x - u, y - v), a) for a, (u, v) in refs.items())
        if dis <= 600:
            pairs[k, x, y] = (round(dis, 1), ref)
    out = []
    for ref, (u, v) in refs.items():
        x0, y0 = origin(u, v)
        locations = [
            (k, x, y, dist) for (k, x, y), (dist, j) in pairs.items() if j == ref
        ] + [(ref, u, v, 0)]
        masks = [
            water(cv.imread(str(folder / f"pu{ref}_{year}.jpg")))
            for year in [2006, 2019, 2022]
        ]
        nearest = distance_to_water(masks)
        opposite = distance_to_water([~m for m in masks])
        for k, x, y, dist in locations:
            xy = shifts(int(2 * (x - x0)), int(2 * (y0 + 1500 - y)), 100)
            for i, (cx, cy) in enumerate(xy):
                p = [circles(m, cx, cy) for m in masks]
                out.append(
                    [
                        k,
                        round(x, 1),
                        round(y, 1),
                        ref,
                        dist,
                        i,
                        *p,
                        int(np.median(p)),
                        round(float(nearest[cy, cx]), 1)
                        if np.isfinite(nearest[cy, cx])
                        else "",
                        round(float(opposite[cy, cx]), 1)
                        if np.isfinite(opposite[cy, cx])
                        else "",
                    ]
                )
    save(
        folder / "neighbors.csv",
        [
            "pu",
            "x",
            "y",
            "anchor",
            "gap_m",
            "shift",
            "p2006",
            "p2019",
            "p2022",
            "median",
            "nearest_m",
            "opposite_m",
        ],
        out,
    )
    # Re-test the earlier published location in the independent frame for the same bay.
    out = []
    old = to.transform(17 + 57 / 60 + 35 / 3600, 40 + 9 / 60 + 14 / 3600)
    for name, coords in [
        ("1999", old),
        ("register", next((x, y) for k, x, y, _ in caves if k == 994)),
        ("Cavallo", refs[520]),
    ]:
        x, y = coords
        for yr in (1997, 2006, 2016, 2019, 2022, 2023):
            a = cv.imread(str(folder / f"Uluzzo{yr}.jpg"))
            x0, y0 = int((x - 751500) / 0.4), int((4449750 - y) / 0.4)
            m = water(a[y0 - 50 : y0 + 51, x0 - 50 : x0 + 51])
            out.append(
                [
                    name,
                    yr,
                    round(np.hypot(x - refs[520][0], y - refs[520][1]), 1),
                    round(np.hypot(x - old[0], y - old[1]), 1),
                    circles(m, 50, 50, 15),
                    circles(m, 50, 50, 50),
                ]
            )
    save(
        folder / "positions.csv",
        ["source", "year", "cavallo_m", "old_m", "blue6", "blue20"],
        out,
    )


def controls(folder):
    from .plan import later

    out = []
    for k, x, y in later(folder):
        masks = [
            water(cv.imread(str(folder / f"cliff{k}_{year}.jpg")))
            for year in [2006, 2019, 2022]
        ]
        nearest = distance_to_water(masks)
        opposite = distance_to_water([~m for m in masks])
        for i, (cx, cy) in enumerate(shifts(300, 300, 100)):
            p = [circles(m, cx, cy) for m in masks]
            out.append(
                [
                    k,
                    i,
                    *p,
                    int(np.median(p)),
                    round(float(nearest[cy, cx]), 1)
                    if np.isfinite(nearest[cy, cx])
                    else "",
                    round(float(opposite[cy, cx]), 1)
                    if np.isfinite(opposite[cy, cx])
                    else "",
                ]
            )
    save(
        folder / "validation.csv",
        ["pu", "shift", "p2006", "p2019", "p2022", "median", "nearest_m", "opposite_m"],
        out,
    )


def castro(folder):
    def unpack(v):
        deg = int(v)
        minutes = int((v - deg) * 100)
        sec = (v - deg) * 10000 - minutes * 100
        return deg + minutes / 60 + sec / 3600

    a, b = 18.2553088, 40.0024736
    org = to.transform(a, b)
    dec = to.transform(unpack(a), unpack(b))
    old = to.transform(18 + 25 / 60 + 49 / 3600, 40 + 24 / 3600)
    masks = [
        water(cv.imread(str(folder / f"Castro{year}.jpg")))
        for year in [2006, 2019, 2022]
    ]
    near = distance_to_water(masks)
    opp = distance_to_water([~m for m in masks])
    out = []
    for source, p in [("paper", old), ("hypothesis", dec)]:
        x, y = p
        for i, (u, v) in enumerate(
            shifts(int((x - 792000) * 2), int((4434500 - y) * 2), 100)
        ):
            out.append(
                [
                    source,
                    round(np.linalg.norm(np.subtract(org, p)), 1),
                    round(np.linalg.norm(np.subtract(old, p)), 1),
                    i,
                    round(float(near[v, u]), 1),
                    round(float(opp[v, u]), 1),
                ]
            )
    save(
        folder / "rotunda.csv",
        ["source", "register_m", "paper_m", "shift", "nearest_m", "opposite_m"],
        out,
    )


def sensitivity(d):

    from pyproj import Transformer
    from scipy.spatial import cKDTree

    back = Transformer.from_crs(32633, 4326, always_xy=True)

    def unpack(v):
        deg = int(v)
        minutes = int((v - deg) * 100 + 1e-7)
        sec = (v - deg) * 10000 - minutes * 100
        if not (minutes < 60 and -0.0001 <= sec < 59.99999):
            return None
        return deg + minutes / 60 + sec / 3600

    points = []
    for name in ["shelf", "monopoli", "cape"]:
        x, y, z, *_ = load(d / (name + ".nc"))
        m = np.isfinite(z) & (z >= -50)
        points.append(np.column_stack((x[m], y[m])))
    tree = cKDTree(np.vstack(points))
    out = []
    for k, x, y, name in catalog(d):
        a, b = map(unpack, back.transform(x, y))
        if a is None or b is None:
            continue

        origin = tree.query((x, y))[0]
        uv = to.transform(a, b)
        dist = tree.query(uv)[0]
        out.append((k, round(origin), round(dist), int(origin > 5000 and dist <= 200)))

    save(d / "alternate.csv", ["pu", "base_m", "alternate_m", "flag"], out)
