import sys
from pathlib import Path

import numpy as np
import rasterio
from images import rows
from pyproj import Transformer
from transects import write


def run(cache, out):
    a = rows("positive")
    x, y = Transformer.from_crs(7791, 4326, always_xy=True).transform(
        *np.array([(float(r["X"]), float(r["Y"])) for r in a]).T
    )
    feature = np.zeros(len(a), np.uint8)
    for f in sorted(cache.glob("N??E???.tif")):
        with rasterio.open(f) as g:
            w, s, e, n = g.bounds
            ok = (x >= w) & (x < e) & (y >= s) & (y < n)
            if ok.any():
                feature[ok] = np.asarray(list(g.sample(zip(x[ok], y[ok]), indexes=1)))[
                    :, 0
                ]
    assert feature.all()
    write(
        out,
        "cover",
        "id X Y angle class2021",
        [[r["id"], r["X"], r["Y"], r["angle"], i] for r, i in zip(a, feature)],
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
