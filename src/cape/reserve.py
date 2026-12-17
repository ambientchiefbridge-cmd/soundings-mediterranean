import sys
from pathlib import Path

from strip import get, rows


def run(cache, out):
    jobs = [
        (r["id"], e, int(r["X"]), int(r["Y"]), 480, 1920, cache)
        for e in ["16", "25"]
        for r in rows(out / "frames.csv")[::-1]
    ]
    get(cache, out / "reserve.csv", jobs)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
