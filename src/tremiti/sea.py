"""Report land connectivity as a function of level and neighbourhood choice."""

import numpy as np
from scipy.io import netcdf_file
from scipy.ndimage import generate_binary_structure, label
from scipy.spatial import cKDTree

from ..furno.shelf import load
from ..survey_tables import save

seeds = {
    "Gargano": (15.94, 41.85),
    "San Domino": (15.49, 42.115),
    "Pianosa": (15.7475, 42.2245),
    "Palagruza": (16.26, 42.392),
}
levels = [50, 70, 80, 90, 98, 100, 110, 120, 125, 128, 130, 133, 140]


def indices(p):
    with netcdf_file(p, mmap=False) as f:
        lat, lon = [f.variables[k][:].copy() for k in ("latitude", "longitude")]
    return {
        k: (int(abs(lat - b).argmin()), int(abs(lon - l).argmin()))
        for k, (l, b) in seeds.items()
    }


def islands(z, h, diag=False):
    return label(z >= -h, structure=generate_binary_structure(2, 2 if diag else 1))[0]


def linked(a, u, v):
    return bool(a[u] and a[u] == a[v])


def critical(z, u, v, diag=False):
    lo, hi = -1, 1600
    if not linked(islands(z, hi / 10, diag), u, v):
        return None
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if linked(islands(z, mid / 10, diag), u, v):
            hi = mid
        else:
            lo = mid
    return hi / 10


def connection_band(z, h, mainland, site):
    from scipy.ndimage import binary_dilation

    before = islands(z, h - 0.1)
    after = islands(z, h)
    band = (after == after[site]) & (z >= -h) & (z < -(h - 0.1))
    patches, _ = label(band)

    def fringe(root):
        return np.unique(patches[binary_dilation(before == before[root])])

    ids = np.intersect1d(fringe(mainland), fringe(site))
    return band, np.isin(patches, ids[ids > 0])


def run(folder):
    p = folder / "gargano.nc"
    x, y, z, flags, _values, _source = load(p)
    keys = indices(p)
    mainland = keys["Gargano"]
    a = np.nan_to_num(z, nan=0.0)
    # Also bar passage across any DEM gaps, start at shallow cells instead.
    valid = z >= -15
    ij = np.column_stack(np.where(valid))
    coastal = cKDTree(np.column_stack((x[valid], y[valid])))
    edges = {k: tuple(ij[coastal.query((x[v], y[v]))[1]]) for k, v in keys.items()}
    log = []
    cross = []
    for k, v in list(keys.items())[1:]:
        h = critical(a, mainland, v)
        diag = critical(a, mainland, v, True)
        water = critical(z, edges["Gargano"], edges[k])
        band, meet = connection_band(a, h, mainland, v)
        cross.append(
            [
                k,
                h,
                diag,
                water,
                band.sum(),
                meet.sum(),
                (meet & (flags == 0)).sum(),
                (meet & (flags == 1)).sum(),
                (meet & (flags == 127)).sum(),
            ]
        )
    save(
        folder / "thresholds.csv",
        [
            "island",
            "four_m",
            "eight_m",
            "finite_m",
            "step_cells",
            "contact",
            "direct",
            "interpolated",
            "unknown",
        ],
        cross,
    )
    for h in levels:
        l = islands(a, h)
        base = l == l[mainland]
        tree = None
        for k, v in list(keys.items())[1:]:
            m = l == l[v]
            land = linked(l, mainland, v)
            gap = 0
            if not land:
                if tree is None:
                    from scipy.ndimage import binary_erosion

                    b = base & ~binary_erosion(base)
                    tree = cKDTree(np.column_stack((x[b], y[b])))
                gap = round(tree.query(np.column_stack((x[m], y[m])))[0].min())
            flooded = m & np.isfinite(z) & (z < 0)
            log.append(
                [
                    k,
                    h,
                    int(land),
                    gap,
                    int(flooded.sum()),
                    int((flooded & (flags == 0)).sum()),
                ]
            )
    save(
        folder / "connections.csv",
        [
            "island",
            "level",
            "linked",
            "centre_gap_m",
            "exposed_cells",
            "flagged_direct",
        ],
        log,
    )


def compare(folder):
    import rasterio
    from rasterio.windows import from_bounds

    def subset(path):
        with rasterio.open(path) as dem:
            w = (
                from_bounds(15.25, 41.38, 16.85, 42.50, transform=dem.transform)
                .round_offsets()
                .round_lengths()
            )
            return dem.read(1, window=w), dem.window_transform(w)

    z, t = subset(folder / "elev.tif")
    sid, _ = subset(folder / "sid.tif")

    def snap(pt):
        x, y = ~t * pt
        return int(y), int(x)

    ind = {k: snap(p) for k, p in seeds.items()}
    mainland = ind["Gargano"]
    out = []
    for k, v in list(ind.items())[1:]:
        h = critical(z, mainland, v)
        _, meet = connection_band(z, h, mainland, v)
        out.append(
            [
                k,
                h,
                critical(z, mainland, v, True),
                meet.sum(),
                (sid[meet] == 1).sum(),
                round(float(z[v]), 1),
            ]
        )
    save(
        folder / "coarse.csv",
        ["island", "four_m", "eight_m", "contact", "gebco", "seed_z"],
        out,
    )
