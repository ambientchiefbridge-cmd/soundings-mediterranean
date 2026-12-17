"""Public heritage and landscape layers around the Marceddi lagoon."""

import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

base = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(base / "src/cape"))
from strip import save


def inventory(cache, out):
    cache.mkdir(exist_ok=True, parents=True)

    def fetch(k):
        p = cache / (k + ".json")
        url = (
            requests.Request(
                "GET",
                "https://webgis.regione.sardegna.it/geoserver/ows",
                params={
                    "service": "WFS",
                    "version": "1.0.0",
                    "request": "GetFeature",
                    "typeName": "dbu:" + k,
                    "bbox": "450000,4391000,464000,4404500,EPSG:7791",
                    "srsName": "EPSG:7791",
                    "outputFormat": "application/json",
                },
            )
            .prepare()
            .url
        )
        if not p.exists():
            r = requests.get(url, timeout=65)
            r.raise_for_status()
            p.write_bytes(r.content)
        a = json.loads(p.read_bytes())
        fs = a["features"]
        assert len(fs) == int(a["totalFeatures"])
        print(k, len(fs), flush=True)
        return [
            k,
            len(fs),
            hashlib.sha256(
                json.dumps(fs, sort_keys=True, separators=(",", ":")).encode()
            ).hexdigest(),
            url,
        ]

    with ThreadPoolExecutor(3) as ex:
        data = list(
            ex.map(
                fetch,
                [
                    "toponimippr",
                    "rep2017_beni_archeologici",
                    "rep2017_beni_paesaggistici",
                    "benipaesaggisticiexart143_pts",
                    "dbgt_10k_22_v05_04_linea_costa_marina",
                    "geologiaareali",
                ],
            )
        )
    save(out / "sources.csv", ["layer", "count", "sha256", "url"], data)


if __name__ == "__main__":
    inventory(*map(Path, sys.argv[1:3]))
