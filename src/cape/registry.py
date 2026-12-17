import hashlib
import json
import sys
import zipfile
from pathlib import Path

import requests

from strip import save


def load(folder, out):
    folder.mkdir(exist_ok=True, parents=True)
    src = []
    tiles = []
    for zone, bbox in [
        ("ferrato", "550600,4349700,555400,4356200"),
        ("alghero", "431440,4500100,432160,4500900"),
    ]:
        for code in (
            [
                "rep2017_beni_archeologici",
                "rep2017_beni_paesaggistici",
                "benipaesaggisticiexart143_pts",
                "geologiaareali",
                "toponimippr",
                "dbgt_10k_22_v05_04_linea_costa_marina",
                "QU2k_fasciacostiera2008_DTM_DSM1m",
            ]
            if zone == "ferrato"
            else ["QU2k_fasciacostiera2008_DTM_DSM1m"]
        ):
            url = (
                requests.Request(
                    "GET",
                    "https://webgis.regione.sardegna.it/geoserver/ows",
                    params={
                        "service": "WFS",
                        "version": "1.0.0",
                        "request": "GetFeature",
                        "typeName": "dbu:" + code,
                        "srsName": "EPSG:7791",
                        "bbox": bbox + ",EPSG:7791",
                        "outputFormat": "application/json",
                    },
                )
                .prepare()
                .url
            )
            p = folder / (zone + "-" + code + ".json")
            if not p.exists():
                r = requests.get(url, timeout=70)
                if not r.content.startswith(b"{"):
                    print("Unavailable", code, flush=True)
                    continue
                p.write_bytes(r.content)
            a = json.loads(p.read_bytes())
            v = a["features"]
            assert len(v) == int(a["totalFeatures"])
            print(zone, code, len(v), flush=True)
            src.append(
                [
                    zone,
                    code,
                    len(v),
                    hashlib.sha256(
                        json.dumps(v, sort_keys=True, separators=(",", ":")).encode()
                    ).hexdigest(),
                    url,
                ]
            )
            if code.startswith("QU2"):
                for q in v:
                    prop = q["properties"]
                    for what in ["dtm"] if zone == "ferrato" else ["dtm", "dsm"]:
                        tiles.append([zone, prop["nomemappa"], what, prop[what]])
    save(out / "sources.csv", ["zone", "layer", "count", "sha256", "url"], src)
    return tiles


def download(folder, out, tiles):
    from concurrent.futures import ThreadPoolExecutor

    def fetch(q):
        zone, name, what, url = q
        p = folder / f"{name}-{what}.zip"
        if not p.exists():
            r = requests.get(url, timeout=90)
            if not r.content.startswith(b"PK"):
                print("No tile", name)
                return q[:3] + ["", url]
            p.write_bytes(r.content)
        with zipfile.ZipFile(p) as z:
            print(zone, name, z.namelist()[0], flush=True)
        return q[:3] + [hashlib.sha256(p.read_bytes()).hexdigest(), url]

    with ThreadPoolExecutor(3) as pool:
        save(
            out / "lidar.csv",
            ["zone", "tile", "kind", "sha256", "url"],
            list(pool.map(fetch, tiles)),
        )


if __name__ == "__main__":
    folder, out = map(Path, sys.argv[1:3])
    download(folder, out, load(folder, out))
