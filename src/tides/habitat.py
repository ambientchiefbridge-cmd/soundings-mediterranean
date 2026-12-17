"""Compare the 28 repeated segments and two manual marks with published habitat polygons."""

import csv
import hashlib
import sys
from pathlib import Path

import shapefile
import shapely as sh
from images import rows
from pyproj import Transformer


def run(path, out):
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "eaab47c696001be0595cb652e7328ee84b54692cb2ef6a7a2d5a12c08e039887"
    )
    source = shapefile.Reader(str(path), encoding="latin1")
    convert = Transformer.from_crs(4326, 7791, always_xy=True)
    shapes = [
        sh.transform(
            sh.geometry.shape(s.__geo_interface__), convert.transform, interleaved=False
        )
        for s in source.iterShapes()
    ]
    tree = sh.STRtree(shapes)
    marks = [
        a
        for a in rows("lines")
        if a["rank19"] == a["rank22"] == "1"
        and min(float(a["coast"]), float(a["older"])) > 0
    ]
    marks.extend(
        [
            {"id": k, "X": x, "Y": y}
            for k, x, y in [("S11_F", 450618, 4334710), ("S30_P", 547702, 4331780)]
        ]
    )
    with out.open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "id",
                "polygon",
                "category",
                "description",
                "inside",
                "distance_m",
                "boundary_m",
            ]
        )
        for m in marks:
            p = sh.Point(float(m["X"]), float(m["Y"]))
            for i in sorted(tree.query_nearest(p)):
                a = source.record(int(i)).as_dict()
                w.writerow(
                    [
                        m["id"],
                        a["polygon"],
                        a["hab_type"],
                        a["orig_hab"],
                        int(shapes[i].covers(p)),
                        round(p.distance(shapes[i]), 2),
                        round(p.distance(shapes[i].boundary), 2),
                    ]
                )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
