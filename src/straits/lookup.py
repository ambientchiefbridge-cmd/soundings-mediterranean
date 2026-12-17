import hashlib
import json
import sys
from pathlib import Path

import requests
from selectors_coast import save


def run(folder, out):
    sources = []
    for label, loc, dist in [
        ("summit", (435900, 4497800), 650),
        ("cove", (431700, 4500600), 450),
    ]:
        for code in ["dbgt_10k_22_v05_05_punto_quotato"] + (
            [
                "QU2k_fasciacostiera2008_DTM_DSM1m",
                "ingombro_DTM_DSM_Alghero2008",
                "dbgt_10k_22_v05_05_curva_livello",
                "rep2017_beni_archeologici",
                "rep2017_beni_paesaggistici",
                "geologiaareali",
            ]
            if label == "cove"
            else []
        ):
            name = label + "-" + code
            path = folder / (name + ".json")
            x, y = loc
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
                        "bbox": f"{x - dist},{y - dist},{x + dist},{y + dist},EPSG:7791",
                        "outputFormat": "application/json",
                    },
                )
                .prepare()
                .url
            )
            if not path.exists():
                r = requests.get(url, timeout=50)
                r.raise_for_status()
                r.json()
                path.write_bytes(r.content)
            doc = json.loads(path.read_bytes())
            features = doc["features"]
            assert len(features) == int(doc["totalFeatures"])
            print(
                name,
                len(features),
                str(features[0]["properties"])[:850] if features else None,
                flush=True,
            )
            sources.append(
                [
                    name,
                    len(features),
                    hashlib.sha256(
                        json.dumps(
                            features, sort_keys=True, separators=(",", ":")
                        ).encode()
                    ).hexdigest(),
                    url,
                ]
            )
    save(out / "local.csv", ["layer", "records", "sha256", "url"], sources)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
