import hashlib
import json
import sys
from pathlib import Path

import requests

from strip import get, rows, save, years


def run(cache, out):
    a = []
    for r in rows(out / "sources.csv"):
        if not (r["layer"].startswith("toponimi") or r["layer"].endswith("marina")):
            continue
        url = r["url"].replace(
            "550600%2C4349700%2C555400%2C4356200", "551000%2C4346000%2C556000%2C4350000"
        )
        assert url != r["url"]
        p = cache / "ground" / ("south-" + r["layer"] + ".json")
        if not p.exists():
            b = requests.get(url, timeout=60)
            b.raise_for_status()
            p.write_bytes(b.content)
        f = json.loads(p.read_bytes())
        v = f["features"]
        assert len(v) == int(f["totalFeatures"])
        a.append(
            [
                "south",
                r["layer"],
                len(v),
                hashlib.sha256(
                    json.dumps(v, sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest(),
                url,
            ]
        )
    save(out / "southern.csv", ["zone", "layer", "count", "sha256", "url"], a)
    years.update({"map": "CTR_1994_2000_GB"})
    jobs = [
        (
            "Parker",
            e,
            553185,
            4348400,
            1200 if e != "map" else 4200,
            2000,
            cache / "img",
        )
        for e in ["map", "54", "06", "coast", "25"]
    ]
    get(cache / "img", out / "parker.csv", jobs)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
