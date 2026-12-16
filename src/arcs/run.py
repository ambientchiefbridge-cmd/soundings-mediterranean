"""Validate the published tables or reproduce the terrain and source point checks."""

import argparse
import hashlib
import re
from pathlib import Path

import rings
from rings import ref, rows, scan

# rings adds the earlier survey modules to the import path.
# isort: split
import cabuel
import calibration
import check_points
import local_check
import sensitivity
import vegetation

import archive
import plates


def digest(f):
    with f.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def restore(folder, download):
    folder.mkdir(parents=True, exist_ok=True)
    archive.packages = {q["package"]: q for q in rows(ref / "packages.csv")}
    for q in rows(ref / "members.csv"):
        tag = q["package"]
        name = q["file"]
        assert re.fullmatch(r"\d{4}_\d{4}", tag)
        assert (
            archive.packages[tag]["url"]
            == f"https://services.data.shom.fr/INSPIRE/telechargement/prepackageGroup/L3D_MAR_CORSE_2017_2018_PACK_DL/prepackage/{tag}/file/{tag}.7z"
        )
        assert re.fullmatch(r"CORSE-MAR_FRA_[\w]+\.(asc|xyz)", name)
        f = folder / name
        if not f.exists():
            if not download:
                a, b = int(q["start"]), int(q["end"])
                chunk = (3 << 20) if name.endswith(".xyz") else b - a
                for j in range(a, b, chunk):
                    if not (folder / f"{tag}-{j}-{min(j + chunk, b)}.bin").exists():
                        raise FileNotFoundError(
                            f"Missing block for {name}. Use --download to fetch it."
                        )
            archive.extract(folder, q)
        if digest(f) != q["sha256"]:
            raise ValueError("Different file " + name)


def verify(out):
    for p in ref.glob("*.csv"):
        if p.stem in ("packages", "members", "habitat_queries", "photos", "targets"):
            continue
        if p.read_bytes().replace(b"\r\n", b"\n") != (
            out / p.name
        ).read_bytes().replace(b"\r\n", b"\n"):
            raise ValueError("Different result in " + p.name)

    def table(s):
        return rows(out / (s + ".csv"))

    assert len(table("grids")) == 354 and len(table("cells")) == 351
    assert sum(int(q["shallow"]) for q in table("cells")) == 32400667
    assert min(float(q["previous_gap_m"]) for q in table("coverage")) == 2236.1
    assert (
        sum(int(q["r" + str(r)]) for q in table("coverage") for r in rings.radii)
        == 9398893
    )
    assert (
        len(table("arcs")) == 3224
        and len(table("ridges")) == 6343
        and len(table("pairs")) == 156
    )
    poses = {(q["X"], q["Y"], q["radius"]): q for q in table("arcs")}
    targets = rows(ref / "targets.csv")
    assert len(targets) == 10
    for t in targets:
        a = poses[t["X"], t["Y"], t["radius"]]
        assert (
            a["raised"] == t["raised"]
            and a["file"].replace("_MNT_", "_PTS_").replace(".asc", ".xyz")
            == t["points"]
        )
    assert [q["raised"] for q in table("profiles") if q["id"] == "B"] == [
        "34",
        "31",
        "33",
    ]
    assert [int(q["both"]) for q in table("thresholds")] == [32, 31, 25, 17, 12, 4, 1]
    assert (
        sum(int(q["local_points"]) for q in table("profiles") if q["day"] == "pooled")
        == 35214
    )
    habitat = next(q for q in table("seagrass") if q["id"] == "B")
    assert (habitat["centre"], habitat["fraction_rim"]) == ("0", "0.9079")
    assert [
        q["adjusted_rise_m"]
        for q in table("cabuel")
        if q["class"] == "both" and q["from_m"] == "14"
    ] == ["0.652", "0.599", "0.703", "0.783"]
    assert (
        len(table("offsets")) == 1281
        and sum(int(q["raised_to_24"]) for q in table("surroundings")) == 26
    )
    assert len(table("controls")) == 768
    for name, expected in (
        ("high bank", 128),
        ("low bank", 20),
        ("hollow", 0),
        ("plain", 0),
        ("missing strip", 0),
        ("patch with gap", 128),
    ):
        assert (
            sum(
                int(q["recovered_spokes"]) > 0
                for q in table("controls")
                if q["scenario"] == name
            )
            == expected
        )
    assert (
        len(rows(ref / "packages.csv")) == 32 and len(rows(ref / "members.csv")) == 364
    )
    images = rows(ref / "photos.csv")
    assert len(images) == 40 and sum(bool(q["included"]) for q in images) == 16
    for t in targets:
        pp = [q for q in images if q["id"] == t["id"]]
        assert len(pp) == 4 and all((q["X"], q["Y"]) == (t["X"], t["Y"]) for q in pp)
        hab = next(q for q in rows(ref / "habitat_queries.csv") if q["id"] == t["id"])
        x, y = int(t["X"]), int(t["Y"])
        assert hab["url"].endswith(
            f"bbox={x - 100}%2C{y - 100}%2C{x + 100}%2C{y + 100}%2CEPSG%3A2154"
        )
    for pic in images:
        if pic["included"]:
            assert (
                digest(ref.parents[1] / "figures/arcs" / pic["included"])
                == pic["sha256"]
            )
    print(
        "Verified topography, pooled and dated profiles, controls and aerial image hashes."
    )


def build(cache, dest, download):
    dest.mkdir(parents=True, exist_ok=True)
    folder = cache / "blocks"
    restore(folder, download)
    scan.run(folder, dest)
    rings.run(folder, dest)
    cabuel.restore(cache / "cabuel", download)
    cabuel.run(cache / "cabuel", dest)
    check_points.run(folder, dest)
    sensitivity.run(dest)
    vegetation.run(cache / "ofb", dest, download)
    local_check.run(folder, cache / "ofb", dest)
    calibration.run(dest)
    plates.island(folder, cache / "ofb", dest, dest / "ring.png")
    plates.cabuel(cache / "cabuel", dest, dest / "cabuel.png")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--download", action="store_true")
    a = p.parse_args()
    if a.cache:
        if a.out is None or a.out.resolve() == ref.resolve():
            p.error("Use a separate --out folder.")
        build(a.cache, a.out, a.download)
    verify(a.out or ref)
