"""Reproduce the platform, shoreward extension and habitat tests."""

import argparse
from pathlib import Path

import bankscreen
import giens_area
import habitat_match
import offsets
import verify_spurs
from coasts import data, replay
from coasts import run as screen
from paths import rows
from paths import run as measure

ref = data / "channels"


def validate(out):
    for target in ref.rglob("*.csv"):
        if target.stem in ("photos", "ofb", "packages", "members"):
            continue
        new = out / target.relative_to(ref)
        if new.read_bytes().replace(b"\r\n", b"\n") != target.read_bytes().replace(
            b"\r\n", b"\n"
        ):
            raise ValueError("Different results in " + str(new))
    photos = rows(ref / "photos.csv")
    assert len(photos) == 65 and len({(p["X"], p["Y"]) for p in photos}) == 15
    assert len({p["included"] for p in photos if p["included"]}) == 13
    for pic in photos:
        if pic["included"]:
            assert (
                replay.digest(data.parent / "figures/channels" / pic["included"])
                == pic["sha256"]
            )
    d = out / "new"
    grids = rows(d / "grids.csv")
    members = rows(ref / "new/members.csv")
    assert len(members) == 332 and len(rows(ref / "new/packages.csv")) == 16
    files = {m["name"]: m["sha256"] for m in members}
    assert all(files[g["file"]] == g["sha256"] for g in grids)
    assert len(grids) == len({(a["west"], a["north"]) for a in grids}) == 308
    assert min(float(a["prior_distance_m"]) for a in grids) > 3000
    assert sum(int(a["shallow"]) for a in grids) == 53043089
    assert sum(int(a["shallow"]) > 0 for a in grids) == 168
    assert len(rows(d / "ridges.csv")) == 1580
    assert sum(int(a["centres"]) for a in rows(d / "radial.csv")) == 4206264
    assert len(rows(d / "platforms.csv")) == 513
    links = rows(d / "links.csv")
    assert len(links) == 91
    for key, n in (
        ("rechecked_directions", 89),
        ("complete_directions", 88),
        ("dry_directions", 5),
    ):
        assert sum(int(a[key]) > 0 for a in links) == n
    trips = rows(d / "follow.csv")
    assert [r["id"] for r in trips] == list("ABCDE")
    assert sum(int(a["source_available"]) for a in trips) == 81
    assert sum(int(a["source_raised"]) for a in trips) == 28
    assert len(rows(d / "cross_sections.csv")) == 92
    tracks = rows(d / "offsets.csv")
    assert len(tracks) == 85
    assert (
        len([a for a in tracks if a["offset_m"] != "0" and a["adequate"] == "1"]) == 32
    )
    assert all(
        a["raised"] == "0" for a in tracks if a["id"] == "B" and a["offset_m"] != "0"
    )
    assert (
        sum(
            int(a["measured"])
            for a in tracks
            if a["id"] == "B" and a["offset_m"] != "0"
        )
        == 107
    )
    b = next(a for a in tracks if a["id"] == "B" and a["offset_m"] == "0")
    assert (b["raised"], b["measured"]) == ("6", "9")
    print("Checked counts, photo hashes and tables.")


def build(cache, out, network):
    out.mkdir(parents=True, exist_ok=True)
    new = out / "new"
    blocks = cache / "blocks"
    replay.base = ref / "new"
    replay.restore(blocks, network)
    screen(blocks, new)
    bankscreen.run(blocks, new)
    measure(blocks, new)
    verify_spurs.run(blocks, new)
    offsets.run(blocks, new)
    habitat_match.run(cache / "ofb", new, ref / "ofb.csv", network)
    giens_area.landmarks(out)
    giens_area.observations(cache, out, network)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--download", action="store_true")
    args = p.parse_args()
    if args.cache:
        if args.out is None or args.out.resolve() == ref.resolve():
            p.error("Use a separate output folder.")
        build(args.cache, args.out, args.download)
    validate(args.out or ref)
