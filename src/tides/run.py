"""Audit published files or rebuild all analyses from hashed inputs."""

import argparse
import csv
import hashlib
import shutil
from pathlib import Path

import cv2 as cv
from images import base, data, rows


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(out=None):
    assert len(rows("frames")) == 45
    for name, count in [
        ("screens", 90),
        ("detail", 30),
        ("context", 18),
        ("offset", 9),
        ("france", 14),
        ("inventories", 14),
    ]:
        rr = rows(name)
        assert len(rr) == count and all(len(r["sha256"]) == 64 for r in rr)
        if name == "france":
            for r in rr:
                assert (
                    digest(base / "figures/tides" / f"{r['id']}-{r['year']}.jpg")
                    == r["sha256"]
                )
    assert len(rows("lines")) == 317
    assert (
        sum(
            m["rank19"] == m["rank22"] == "1"
            and min(float(m["coast"]), float(m["older"])) > 0
            for m in rows("lines")
        )
        == 28
    )
    assert [
        r["series"]
        for r in rows("double")
        if int(r["rank"]) == 1 and float(r["contrast"]) > 0
    ] == ["68", "97", "06", "16", "19", "coast", "25"]
    assert [
        sum(int(r[k]) for r in rows("dense"))
        for k in ("centres", "trials", "prefilter", "near_positive", "other_positive")
    ] == [3223084, 38677008, 2656, 78, 47]
    assert len(rows("cover")) == len(rows("positive")) == 125
    water = []
    for r, c in zip(rows("positive"), rows("cover")):
        assert all(r[k] == c[k] for k in ("id", "X", "Y", "angle"))
        if c["class2021"] == "80" and r["near"] == "0":
            water.append(min(float(r["coast"]), float(r["older"])))
    assert len(water) == 33 and max(water) == 5.019
    assert len(rows("oak")) == 82 and sum(int(r["strict"]) for r in rows("oak")) == 52
    assert [int(r["extreme"]) for r in rows("relabel")] == [982, 81]
    if out is not None:
        for n in [
            "frames",
            "lines",
            "double",
            "sensitivity",
            "profile",
            "neighbours",
            "stations",
            "dense",
            "jitter",
            "positive",
            "cover",
            "transfer",
            "french_profiles",
            "nearby",
            "inventories",
            "habitat",
            "annual",
            "oak",
            "relabel",
            "subsets",
            "geosource",
            "geology",
            "france",
        ]:
            with (out / (n + ".csv")).open(encoding="utf8") as f:
                assert list(csv.DictReader(f)) == rows(n), n
        print("23 rebuilt tables match.")
    print(
        "Verified screening counts, original French image hashes, paired bands, land cover and pile comparison."
    )


def rebuild(cache, out, download):
    import charts
    import controls
    import cover
    import dense
    import frames
    import geology
    import habitat
    import heritage
    import oaks
    import requests
    import search
    import transects
    import transfer

    cv.setNumThreads(1)
    out.mkdir(parents=True, exist_ok=True)
    assert out.resolve() != data.resolve()
    (cache / "sard").mkdir(exist_ok=True, parents=True)
    for name in ("sources", "screens", "context", "detail", "offset", "france"):
        for r in rows(name):
            if name == "sources":
                dest = cache / r["file"]
            elif name == "france":
                dest = cache / f"{r['id']}-{r['year']}.jpg"
                if not dest.exists():
                    shutil.copyfile(base / "figures/tides" / dest.name, dest)
            else:
                dest = cache / "sard" / f"{r['id']}-{r['layer']}.jpg"
            if download and not dest.exists():
                res = requests.get(r["url"], timeout=120)
                res.raise_for_status()
                assert hashlib.sha256(res.content).hexdigest() == r["sha256"], r["url"]
                dest.write_bytes(res.content)
            assert digest(dest) == r["sha256"], dest
    frames.run(cache, out)
    for model in [search, controls, transfer, dense]:
        model.run(cache / "sard", out / "lines.csv" if model is search else out)
    # Mark lists in each module are the frozen inputs to that step. Check their regeneration below.
    cover.run(cache, out)
    transects.sardinia(cache / "sard", out)
    transects.france(cache, out)
    geology.run(cache, out, download)
    heritage.run(cache / "heritage", out, download)
    habitat.run(cache / "hab.zip", out / "habitat.csv")
    oaks.run(cache / "7882159S1_Wood sample list.xlsx", out)
    charts.plot(out, out)
    check(out)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--cache", type=Path)
    cli.add_argument("--out", type=Path)
    cli.add_argument("--download", action="store_true")
    args = cli.parse_args()
    if args.cache:
        if not args.out:
            cli.error("Supply an output folder with --cache.")
        rebuild(args.cache, args.out, args.download)
    else:
        check(args.out)
