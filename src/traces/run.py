"""Rebuild tables from the archive manifests in an isolated directory."""

from pathlib import Path
import argparse, json
import audit, boxes, coast, figures, giens, joins, soundings, test_shapes
import replay, search
from audit import records
from giens import scan

root = Path(__file__).resolve().parents[2]
source = root / "data/traces"


def mapping(dest):
    features = []

    def coord(x, y):
        return [round(v, 7) for v in scan.to_wgs.transform(float(x), float(y))]

    def add(title, group, kind, geom, color):
        features.append(
            dict(
                type="Feature",
                properties={
                    "name": title,
                    "category": group,
                    "marker-size": "small",
                    "marker-color": color,
                    "stroke": color,
                    "stroke-width": 2,
                },
                geometry=dict(type=kind, coordinates=geom),
            )
        )

    for r in records(dest / "hollows.csv"):
        add(
            r["patch"] + " • sample within a habitat match",
            "Terrain only",
            "Point",
            coord(r["sample_X"], r["sample_Y"]),
            "#cf8706",
        )
    for r in records(dest / "cores.csv"):
        add(
            r["core"] + " if EPSG " + r["scenario_epsg"],
            "Core interpretation",
            "Point",
            coord(r["X"], r["Y"]),
            "#ac4092",
        )
    for r in records(dest / "crests.csv"):
        add(
            r["id"] + " • ridge fit",
            "Crest",
            "LineString",
            [coord(*p) for p in joins.endpoints(r)],
            "#00636e",
        )
    (dest / "giens.geojson").write_text(
        json.dumps(
            {"type": "FeatureCollection", "features": features},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf8",
        newline="\n",
    )


def build(cache, dest, network):
    cache.mkdir(exist_ok=True, parents=True)
    dest.mkdir(exist_ok=True, parents=True)
    remote = cache / "new"
    local = cache / "local"
    hab = cache / "ofb"
    for k in ("local", "new"):
        replay.base = source / k
        replay.restore(cache / k, network)
    if not network:
        for t, _, _ in soundings.surveys:
            if not (cache / (t + ".7z")).exists():
                raise FileNotFoundError("Missing " + t)
        for zone, name, url in giens.urls():
            if zone == "West" and name.endswith(
                ("biocenose_aamp_pol", "observations_aamp_pt")
            ):
                if not (hab / (zone + "_" + name)).exists():
                    raise FileNotFoundError(name)
    search.previous = coast.footprints
    search.run(remote, dest / "new")
    z, mode, points = giens.load(local, hab)
    _, shore, P, _, _ = giens.search(z, mode, points, dest)
    soundings.compare(cache, dest)
    audit.offsets(shore, P, cache, dest)
    audit.clouds(local, remote, dest)
    joins.inspect(dest, hab)
    boxes.probe(z, mode, dest)
    test_shapes.assess(z, dest)
    mapping(dest)
    figures.make(local, remote, hab, dest, dest / "figures")


def verify(dest):
    for file in sorted(source.rglob("*.csv")):
        if file.stem in ("aerial", "packages", "members"):
            continue
        test = dest / file.relative_to(source)
        if test.read_bytes().replace(b"\r\n", b"\n") != file.read_bytes().replace(
            b"\r\n", b"\n"
        ):
            raise ValueError("Different table " + str(test))
    for im in records(source / "aerial.csv"):
        if im["included"]:
            assert (
                replay.digest(root / "figures/traces" / im["included"]) == im["sha256"]
            )
    assert len(json.loads((dest / "giens.geojson").read_bytes())["features"]) == 74
    assert json.loads((dest / "giens.geojson").read_bytes()) == json.loads(
        (source / "giens.geojson").read_bytes()
    )
    grids = records(dest / "new/grids.csv")
    assert len(grids) == len(set(r["file"] for r in grids)) == 244
    assert min(float(r["prior_distance_m"]) for r in grids) >= 1898
    assert sum(int(r["shallow"]) for r in grids) == 18172168
    assert len(records(dest / "hollows.csv")) == 27
    assert all(
        float(r["min_separation_m"]) > 4 for r in records(dest / "junctions.csv")
    )
    assert all(
        not int(r["above_015"])
        for r in records(dest / "boxes.csv") + records(dest / "fine.csv")
    )
    print("Tables, map and photo digests checked")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path)
    p.add_argument("--output", type=Path)
    p.add_argument("--download", action="store_true")
    args = p.parse_args()
    if args.cache:
        if args.output is None or args.output.resolve() == source.resolve():
            p.error("Use a separate output directory")
        build(args.cache, args.output, args.download)
    verify(args.output or source)
