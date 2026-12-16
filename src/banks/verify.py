"""Offline release checks. Optionally compare an independently reconstructed run."""

from pathlib import Path
import sys, json
from collections import Counter
from replay import base, rows
from retest import band
from search import pairs
import numpy as np


def check():
    files = rows("members")
    assert len(files) == len(set(f["name"] for f in files)) == 532
    assert len(set(r["archive"] for r in files)) == 37
    assert sum(r["name"].endswith(".asc") for r in files) == 451
    cells = rows("cells")
    lines = {r["id"]: r for r in rows("ridges")}
    assert len(cells) == 244 and sum(int(c["shallow_union"]) for c in cells) == 26221973
    assert sum(int(c["shallow_union"]) > 0 for c in cells) == 140
    assert min(float(c["prior_distance_m"]) for c in cells) > 8
    assert len(lines) == len(rows("ridges")) == 1612
    assert Counter(r["type"] for r in rows("pairs")) == {"parallel": 41, "corner": 2}
    assert all(p["first"] in lines and p["second"] in lines for p in rows("pairs"))

    def fake(x, y, angle):
        return ["test", str(angle), x, y, 0, 0, 10, 0, 0, 20, angle, -4]

    assert pairs([fake(0, 0, 0), fake(10, 10, 90)])[0][1] == "corner"
    assert not pairs([fake(0, 0, 0), fake(2, 2, 0)])
    pts = np.array(
        [[x, y, z] for x in (-1, 0, 1) for y, z in ((-4, -6), (0, -5), (4, -5.5))]
    )
    assert band(pts, 0, 0, 0, 15)[-1] == 0.5 and band(pts[1:], 0, 0, 0, 15)[-1] == ""
    a = [x for x in rows("retest") if x["source"] == "LR2011"]
    assert (
        len(a),
        sum(bool(x["above_higher_flank"]) for x in a),
        sum(float(x["above_higher_flank"] or 0) > 0.15 for x in a),
    ) == (87, 28, 7)
    matched = rows("matched")
    assert (
        len(matched),
        sum(float(x["centre_advantage_m"]) > 0.15 for x in matched),
        sum(int(x["n_valid_offsets"]) for x in matched),
        sum(int(x["n_offsets_above_15cm"]) for x in matched),
    ) == (27, 6, 139, 1)
    assert [
        int(r["nodes"]) for r in rows("lows") if r["threshold_cm_below_IGN69"] == "515"
    ] == [5748, 4717, 5320]
    assert sum(int(r["at_or_above_minus_1_6"]) for r in rows("corridor")) == 3318
    obs = [
        r
        for r in rows("stations")
        if r["area"] == "Lavezzu" and "observations" in r["layer"]
    ]
    assert len(obs) == 99 and float(obs[0]["distance_to_reference_m"]) == 140.33
    assert (
        min(float(r["distance_to_reference_m"]) for r in obs if "libre" in r["method"])
        == 1142.83
    )
    folder = base.parents[1] / "docs/banks"
    frames = json.loads(
        (folder / "frames.js").read_text().split("=", 1)[1].strip().rstrip(";")
    )
    assert len(frames) == 6
    for k, r in frames.items():
        n = r["size"]
        data = np.fromfile(folder / (k + ".bin"), dtype="<i2").reshape(n, n // 2)
        assert 0 <= r["row"] < n and r["marks"] and np.any(data[r["row"]] != 32767)
        for m in r["marks"]:
            assert 0 <= m[0] < n and 0 <= m[1] < n
        for name in [k] + [k + "-" + l for l in r["layers"]]:
            assert (folder / (name + ".jpg")).read_bytes().startswith(b"\xff\xd8")
    if len(sys.argv) > 1:
        for name in (
            "cells corridor cover grids habitat lows matched ofb offsets pairs retest ridges sections stations"
        ).split():
            filename = name + ".csv"
            if (base / filename).read_bytes() != (
                Path(sys.argv[1]) / filename
            ).read_bytes():
                raise ValueError(filename + " differs")
    print("Release verified")


if __name__ == "__main__":
    check()
