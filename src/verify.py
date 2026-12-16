"""Audit the release locally. No downloads required."""

import itertools
import json
from datetime import date

import cv2
from replay import D, rows

from checks import boot


def audit():
    b = json.loads((D / "windows.json").read_text())
    assert (
        len(b) == 387
        and sum(w["centres"] for w in b) == 8278412
        and sum(w["peaks"] for w in b) == 5763
    )
    for w in b:
        fs = w["fs"]
        assert len(fs) == 3
        assert all(f["t"] == fs[0]["t"] for f in fs + w["history"])
        assert all(
            abs((date.fromisoformat(x["date"]) - date.fromisoformat(y["date"])).days)
            >= 12
            for x, y in itertools.combinations(fs, 2)
        )
    rs = rows("references.csv")
    ps = rows("peaks.csv")
    ms = rows("matches.csv")
    short = rows("shortlist.csv")
    assert len(rs) == 569 and len(ps) == 5450 and len(ms) == 591 and len(short) == 26
    assert sum(r["remains"] == "rs" for r in rs) == 445
    assert len({r["sector"] for r in rs}) == 19
    assert set("R" + j for w in b for j in w["ids"]) == set(r["id"] for r in rs)
    good = lambda r: (
        float(r["median_q"]) >= 20
        and min(float(r[k] or 0) for k in ("q1", "q2", "q3")) >= 8
    )
    assert [r["id"] for r in ps if good(r)] == [r["id"] for r in ms]
    assert sum(float(r["q2021"] or 0) >= 8 for r in ms) == 246
    assert sum(float(r["q2019"] or 0) >= 8 for r in ms) == 262
    spins = json.loads((D / "rotations.json").read_text())
    flags = []
    for r in ms:
        five = min(float(r[k] or 0) for k in ("q2021", "q2019")) >= 8
        far = min(int(r[k]) for k in ("port_m", "pleiades_m")) >= 1000
        assert five == bool(int(r["five"])) and far == bool(int(r["far"]))
        if five:
            s = spins[r["id"][1:]]
            a, c = s["rotations"]
            assert (a[0], c[0]) == (float(r["q2021"]), float(r["q2019"]))
            z = [
                min(x, y)
                for x, y in zip(a[1:], c[1:])
                if x is not None and y is not None
            ]
            assert len(z) == int(r["rotations"]) and sum(v >= 8 for v in z) == int(
                r["also_pass"]
            )
            if far and len(z) >= 12 and max(z) < 8:
                flags.append(r)
    assert flags == short
    five = [r for r in ms if r["five"] == "1"]
    assert len(five) == 161 and sum(int(r["far"]) for r in five) == 102
    for g in [ms, five]:
        data = [
            dict(
                key=r["window"],
                distance=int(r["port_m"]),
                eligible=int(r["eligible"]),
                near250=int(r["near250"]),
                near500=int(r["near500"]),
            )
            for r in g
        ]
        for t in [250, 500]:
            expected = sum(r["near" + str(t)] / r["eligible"] for r in data)
            print(
                len(data),
                t,
                "observed",
                sum(r["distance"] <= t for r in data),
                "expected",
                round(expected, 2),
                "difference interval (pp)",
                [round(v * 100, 2) for v in boot(data, t)],
            )
    doc = D.parent / "docs"
    web = json.loads(
        (doc / "data.js")
        .read_text(encoding="utf8")
        .split("=", 1)[1]
        .strip()
        .rstrip(";")
    )
    ids = {r["id"] for r in rs + ms} | {"L1"}
    assert {r["id"] for r in web["items"]} == ids
    for r in web["items"]:
        im = cv2.imread(str(doc / "tiles" / (r["id"] + ".webp")))
        n = 161 if r["id"] == "L1" else 81
        assert im.shape == (n, n * (len(r["dates"]) + 1), 3), r["id"]
    extra = rows("additional-tests.csv")
    assert len(extra) == 400 and len({row["id"] for row in extra}) == 34
    for r in web["items"]:
        if not r.get("extra"):
            continue
        tests = [row for row in extra if row["id"] == r["id"]]
        assert [
            [
                row["date"],
                float(row["q"]) if row["q"] else None,
                int(row["minimum_samples"]),
            ]
            for row in tests
        ] == r["extra"]
        im = cv2.imread(str(doc / "time" / (r["id"] + ".webp")))
        assert im.shape == (81, 81 * len(tests), 3)
        for row in tests:
            assert bool(int(row["passed"])) == (float(row["q"] or 0) >= 8)
    print(len(extra), "additional observations checked")
    print(len(ids), "entries checked")


if __name__ == "__main__":
    audit()
