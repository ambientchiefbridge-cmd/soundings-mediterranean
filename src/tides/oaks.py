"""Independent tabulation from EXPLO, Ploča Mičov Grad, S1 (Bolliger et al., 2023)."""

import csv
import hashlib
import itertools
import sys
from pathlib import Path
from statistics import median

import openpyxl


def write(out, name, header, rr):
    with (out / (name + ".csv")).open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header.split())
        w.writerows(rr)


def exact(a, b):
    # Count all allocations of phase labels to year medians, including those tied in rank.
    vals = a + b
    score = [sum((v > u) * 2 + (v == u) for u in vals) for v in vals]
    total = 0
    extreme = 0
    actual = abs(sum(score[len(a) :]) - len(b) * len(vals))
    for c in itertools.combinations(score, len(b)):
        total += 1
        extreme += abs(sum(c) - len(b) * len(vals)) >= actual
    return extreme, total


def run(path, out):
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "8499e3f6152e5dd5e49b3b9fe892a6ab41b7b334bdfc235a813e6ff28e3bca22"
    )
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    obs = list(wb["S1_WoodSampleList"].values)[4:]
    wb.close()
    assert len(obs) == 800
    piles = [
        r
        for r in obs
        if r[2] == "P" and r[5] == "Quercus sp." and r[13] in ("4a", "4b", "5a")
    ]
    edge = ("autumn/winter", "spring/summer", "Spring", "Summer", "present")

    def strict(r):
        return r[1] == "Field_1" and r[8] == "a" and r[3] == 8 and r[12] in edge

    write(
        out,
        "oak",
        "sample phase field round grade edge surface_cm2 rings first_rel_BCE last_rel_BCE group strict",
        [
            [
                r[0],
                r[13],
                r[1],
                int(r[3] == 8),
                r[8],
                r[12],
                r[4],
                r[10],
                -r[7] + r[10] - 1,
                -r[7],
                r[9],
                int(strict(r)),
            ]
            for r in piles
        ],
    )
    tests = []
    years = []
    for p in ("4a", "4b", "5a"):
        for mode in ("all", "strict", "dormant", "unmarked", "fifty"):
            s = [
                r
                for r in piles
                if r[13] == p
                and (
                    mode == "all"
                    or (
                        strict(r)
                        and (mode != "dormant" or r[12] == "autumn/winter")
                        and (mode != "unmarked" or not r[6])
                        and (mode != "fifty" or r[10] >= 50)
                    )
                )
            ]
            if not s:
                continue
            ends = sorted({-r[7] for r in s}, reverse=True)
            if mode == "strict":
                for year in ends:
                    h = [r for r in s if r[7] == -year]
                    years.append(
                        [
                            p,
                            year,
                            len(h),
                            median(r[4] for r in h),
                            median(r[10] for r in h),
                            " ".join(str(r[0]) for r in h),
                        ]
                    )
            overlap = [
                sum(r[7] - r[10] + 1 <= -y <= r[7] for r in s)
                for y in (1424, 1389, 1363)
            ]
            tests.append(
                [
                    p,
                    mode,
                    len(s),
                    len(ends),
                    median(r[4] for r in s),
                    median(r[10] for r in s),
                    *overlap,
                ]
            )
    write(
        out,
        "subsets",
        "phase subset samples end_years median_cm2 median_rings spans1424 spans1389 spans1363",
        tests,
    )
    write(out, "annual", "phase last_rel_BCE n median_cm2 median_rings samples", years)
    stats = []
    for col in (3, 4):
        a, b = ([r[col] for r in years if r[0] == p] for p in ("4a", "5a"))
        ext, n = exact(a, b)
        shifts = [
            median(bb) - median(aa)
            for k in range(len(a) + len(b))
            for aa, bb in [
                (a[:k] + a[k + 1 :], b)
                if k < len(a)
                else (a, b[: k - len(a)] + b[k - len(a) + 1 :])
            ]
        ]
        stats.append(
            [
                ("area", "rings")[col - 3],
                len(a),
                len(b),
                median(a),
                median(b),
                min(shifts),
                max(shifts),
                ext,
                n,
                round(ext / n, 8),
            ]
        )
    write(
        out,
        "relabel",
        "metric years4a years5a median4a median5a drop_min_shift drop_max_shift extreme allocations fraction",
        stats,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
