"""Screen additional coastal grids after excluding all earlier search footprints."""

import csv
import sys
from pathlib import Path

import shapely as sh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "traces"))
import coast
import replay
import search

scan = search.scan
data = Path(__file__).resolve().parents[2] / "data"


def coverage(data):
    previous = list(coast.footprints(data).geometries)
    for f in csv.DictReader((data / "traces/new/grids.csv").open()):
        x, y = int(f["west"]), int(f["north"])
        previous.append(sh.box(x - 0.5, y - 999.5, x + 999.5, y + 0.5))
    return sh.STRtree(previous)


def run(cache, dest):
    search.previous = coverage
    search.run(cache, dest)


if __name__ == "__main__":
    cache, dest = map(Path, sys.argv[1:3])
    if "--download" in sys.argv:
        replay.base = data / "channels/new"
        replay.restore(cache, True)
    run(cache, dest)
