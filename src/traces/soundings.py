"""Read historical Shom sounding files. Retain their original LAT depths separately."""

from pathlib import Path
import hashlib, sys, csv, subprocess, requests, numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree
from giens import scan

surveys = [
    ("S189600600", "AVANT_1970", "36a8f9d896849c6221c96a8158222290"),
    ("S196900900", "AVANT_1970", "ad001e62d5b18cdaf78f23b879ca3c84"),
    ("S199105500", "1990-2005", "55c2df23ed819bddb28b11558b020bbb"),
]


def read(folder):
    for tag, series, digest in surveys:
        url = f"https://services.data.shom.fr/INSPIRE/telechargement/prepackageGroup/LEVES_BATHY_{series}_PACK_DL/prepackage/{tag}/file/{tag}.7z"
        path = folder / (tag + ".7z")
        if not path.exists():
            r = requests.get(url, timeout=100)
            r.raise_for_status()
            path.write_bytes(r.content)
        assert hashlib.md5(path.read_bytes()).hexdigest() == digest
        member = tag + "/" + tag + ".xyz"
        raw = subprocess.check_output(["tar", "-xOf", str(path), member])
        assert b"LAT" in raw.split(b"\n", 3)[2]
        import io

        a = np.loadtxt(io.BytesIO(raw), skiprows=3, delimiter=",")
        x, y = Transformer.from_crs(4326, 2154, always_xy=True).transform(
            a[:, 0], a[:, 1]
        )
        yield tag, url, digest, x, y, a[:, 2]


def compare(folder, dest):
    meta = []
    records = []
    patches = list(csv.DictReader((dest / "hollows.csv").open()))
    cores = list(csv.DictReader((dest / "cores.csv").open()))
    for tag, url, digest, x, y, d in read(folder):
        test = (x >= 954670) & (x < 955370) & (y > 6222760) & (y <= 6223460)
        meta.append(
            [
                tag,
                url,
                digest,
                len(x),
                int(test.sum()),
                int((test & (np.abs(d - 5) <= 0.5)).sum()),
            ]
        )
        pts = cKDTree(np.c_[x, y])
        for k, X, Y in (
            [(r["patch"], float(r["sample_X"]), float(r["sample_Y"])) for r in patches]
            + [
                (r["core"] + "-" + r["scenario_epsg"], float(r["X"]), float(r["Y"]))
                for r in cores
            ]
            + [("elbow", 954717, 6222852)]
        ):
            dist, i = pts.query((X, Y))
            records.append(
                [tag, k, round(dist, 2), round(x[i], 2), round(y[i], 2), d[i]]
            )
    scan.write(
        dest / "surveys.csv",
        "survey url md5 records in_700m_square depth_4.5_to_5.5_LAT_in_square",
        meta,
    )
    scan.write(
        dest / "nearest.csv", "survey reference separation_m X Y depth_LAT_m", records
    )
    print([(r[0], r[3:]) for r in meta])


if __name__ == "__main__":
    compare(*map(Path, sys.argv[1:]))
