"""Use the existing crest pairing test beyond the previous search footprints."""

import csv, sys, shapely as sh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "banks"))
import search, replay
from search import previous


def footprints(data):
    shapes = list(previous(data).geometries)
    for r in csv.DictReader((data / "banks/members.csv").open()):
        if r["name"].endswith(".asc"):
            x, y = [int(a) * 1000 for a in r["name"].split("_")[2:4]]
            shapes.append(sh.box(x - 0.5, y - 999.5, x + 999.5, y + 0.5))
    return sh.STRtree(shapes)


if __name__ == "__main__":
    cache, dest = map(Path, sys.argv[1:3])
    replay.base = Path(__file__).resolve().parents[2] / "data/traces/new"
    replay.restore(cache, network="--download" in sys.argv)
    search.previous = footprints
    search.run(cache, dest)
