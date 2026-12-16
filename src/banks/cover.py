"""Intersect the sensitivity mask and selected fits with OFB map polygons, not field points."""

from pathlib import Path
import sys, csv, shapely as sh, cv2, numpy as np
from terrain import scan, mosaic
from ofb import urls, get, refs, shape


def run(folder, dest, cache):
    cache.mkdir(parents=True, exist_ok=True)
    rr = list(csv.DictReader((dest / "ridges.csv").open()))
    z = cv2.medianBlur(mosaic(folder, 954000, 6225200, 1700, 4200), 5)[200:4100]
    distance = np.argmax(z >= -0.3, axis=1)[:, None] - np.arange(z.shape[1])[None, :]
    mask = (distance > 75) & (distance <= 450) & (z >= -1.6) & (z < 0)
    i, j = np.where(mask)
    samples = {"West": {"above-1.6": (954000 + j, 6225000 - i)}, "Giens": {}}
    for r in rr:
        if r["id"][:9] not in ["0956_6219", "0957_6219"]:
            continue
        a = np.radians(float(r["angle"]))
        d = np.linspace(-0.45, 0.45, 41) * float(r["length"])
        samples["Giens"][r["id"]] = (
            float(r["X"]) + d * np.cos(a),
            float(r["Y"]) + d * np.sin(a),
        )
    out = []
    survey = []
    sources = []
    totals = []
    for item in urls():
        key, layer, url = item
        features = get(item, cache)
        sources.append([key, layer, len(features), url])
        if layer.endswith("_pt"):
            for f in features:
                p = f["properties"]
                survey.append(
                    [
                        key,
                        layer,
                        p.get("station"),
                        p.get("date_obs", p.get("annee")),
                        p.get("typ_stat"),
                        p.get("profondeur"),
                        p.get("obs_subst", p.get("habitat")),
                        round(shape(f["geometry"]).distance(refs[key]), 2),
                    ]
                )
            continue
        trees = [shape(f["geometry"]) for f in features]
        index = sh.STRtree(trees)
        for target, (x, y) in samples[key].items():
            anyhit = np.zeros(len(x), bool)
            grass = anyhit.copy()
            for t in sorted(index.query(sh.box(min(x), min(y), max(x), max(y)))):
                g = trees[t]
                p = features[t]["properties"]
                hits = sh.contains_xy(g, x, y)
                if not hits.any():
                    continue
                out.append(
                    [
                        key,
                        target,
                        features[t]["id"],
                        p["lib_eunis"],
                        p["cod_eur27"],
                        p["validation"],
                        p["date_val"],
                        len(x),
                        hits.sum(),
                    ]
                )
                anyhit |= hits
                if str(p["cod_eur27"]) == "1120":
                    grass |= hits
            totals.append([key, target, len(x), anyhit.sum(), grass.sum()])
    scan.write(
        dest / "habitat.csv",
        "area target feature class eur27 validated date_field samples hits",
        out,
    )
    scan.write(
        dest / "stations.csv",
        "area layer station observed method depth substrate distance_to_reference_m",
        sorted(survey, key=lambda r: (r[0], r[-1])),
    )
    scan.write(dest / "ofb.csv", "area layer count url", sources)
    scan.write(dest / "cover.csv", "area target samples covered posidonia", totals)
    for group in samples:
        print(group, np.sum([r[2:] for r in totals if r[0] == group], axis=0))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
