"""Post-hoc whole-island coverage experiment, no known coordinates for selection."""

import math
from concurrent.futures import ThreadPoolExecutor

from ..survey_tables import rows, save
from ..wake.plan import proposals, root
from . import edges


def choose(folder, out):
    records = sorted(
        proposals(folder / "shore.json"), key=lambda r: (-r[-1], r[0], r[1])
    )
    prior = {
        (int(q["X"]), int(q["Y"])): q["id"] for q in rows(root / "data/wake/heads.csv")
    }
    chosen = []
    for r in records:
        if any(math.dist(r[:2], q[1:3]) < 132 for q in chosen):
            continue
        k = prior.get(r[:2], f"D{len(chosen) + 1:03}")
        chosen.append((k, *r, round(r[5] / 3, 3)))
    save(
        out / "dense.csv",
        ["id", "X", "Y", "angle", "width", "area", "reach", "ratio", "advance"],
        chosen,
    )


def run(folder, out):
    choose(folder, out)
    counts = []
    results = []

    def one(q):
        return edges.evaluate(folder, q, advance=float(q["advance"]))

    with ThreadPoolExecutor(3) as ex:
        for tally, lines in ex.map(one, rows(out / "dense.csv")):
            counts.extend(tally)
            results.extend(lines)
    save(
        out / "dense_counts.csv",
        ["id", "mode", "role", "proposed", "usable", "kept"],
        counts,
    )
    save(
        out / "dense_lines.csv",
        ["id", "mode", "role", "rank", "east", "north", "angle", "length", "score"],
        results,
    )
