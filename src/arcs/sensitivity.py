"""Compare identical azimuths on both visits as the required relief increases."""

import csv
import sys
from pathlib import Path


def run(dest):
    with (dest / "spokes.csv").open(encoding="utf8") as f:
        r = {d: {} for d in ("pooled", "2018-02-11", "2018-09-03")}
        for row in csv.DictReader(f):
            if row["id"] == "B":
                r[row["day"]][int(row["degrees"])] = float(row["rise"])
    assert all(set(q) == set(range(0, 360, 10)) for q in r.values())
    with (dest / "thresholds.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["over_m", "pooled", "february", "september", "both", "either"])
        for limit in (0, 0.12, 0.25, 0.4, 0.5, 0.6, 1.0):
            p, a, b = ({t for t, v in q.items() if v > limit} for q in r.values())
            w.writerow([limit, len(p), len(a), len(b), len(a & b), len(a | b)])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
