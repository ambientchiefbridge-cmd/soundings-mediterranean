from pathlib import Path
from pyproj import Transformer
import shapely as sh, csv, json


def prior(root):
    prev = json.loads((root / "windows.json").read_bytes()) + [
        json.loads((root / "iunca.json").read_bytes())
    ]
    areas = [
        (32600 + r["zone"], (r["X"], r["Y"] - 10240, r["X"] + 10240, r["Y"]))
        for r in prev
    ]
    areas.extend(
        [
            (r["crs"], list(map(float, r["bounds"].split(","))))
            for r in csv.DictReader((root / "archive.csv").open(encoding="utf8"))
        ]
    )
    for k, crs, h in [
        ("seabed/grid", 25831, 1500),
        ("prehistory/windows", 3765, 1600),
        ("crossings/windows", 3765, 1600),
    ]:
        for r in csv.DictReader((root / (k + ".csv")).open(encoding="utf8")):
            x, y = int(r["X"]), int(r["Y"])
            areas.append((crs, (x - h, y - h, x + h, y + h)))
    trs = {
        k: Transformer.from_crs(k, 2154, always_xy=True)
        for k in set(a[0] for a in areas)
    }
    return sh.STRtree(
        [
            sh.Polygon([trs[k].transform(x, y) for x, y in sh.box(*b).exterior.coords])
            for k, b in areas
        ]
    )


def gaps(root, path):
    tree = prior(root)
    seen = set()
    for row in csv.DictReader((path / "grids.csv").open()):
        x, y = int(row["west"]), int(row["north"])
        if (x, y) in seen:
            continue
        seen.add((x, y))
        geom = sh.box(x - 0.5, y - 999.5, x + 999.5, y + 0.5)
        yield (
            row["file"][14:23],
            round(geom.distance(tree.geometries[tree.nearest(geom)]), 1),
        )


if __name__ == "__main__":
    a = list(
        gaps(
            Path(__file__).resolve().parents[2] / "data",
            Path(__file__).resolve().parents[2] / "data/relief",
        )
    )
    print(len(a), sorted(a, key=lambda r: r[1])[:6], sum(r[1] == 0 for r in a))
