import csv
import hashlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2 as cv
import requests

base = Path(__file__).resolve().parents[2]
data = base / "data/tides"
years = {
    "coast": "Mosaico_ortofoto_costa_2022",
    "19": "Mosaico_ortofoto_2019",
    "25": "Mosaico_ortofoto_2025",
    "06": "ortofoto_2006_2008_costa",
    "54": "ortofoto_1954_1955",
    "40": "ortofoto_1940_1945",
    "68": "ortofoto_1968",
    "16": "ortofoto_2016",
    "77": "ortofoto_1977_1978",
    "97": "ortofoto_1997_costa",
}


def fetch(arg):
    key, epoch, x, y, width, n, cache = arg
    u = (
        requests.Request(
            "GET",
            "https://webgis.regione.sardegna.it/geoserverraster/ows",
            params={
                "service": "WMS",
                "version": "1.1.1",
                "request": "GetMap",
                "layers": "raster:" + years[epoch],
                "styles": "",
                "srs": "EPSG:7791",
                "bbox": f"{x - width // 2},{y - width // 2},{x + width // 2},{y + width // 2}",
                "format": "image/jpeg",
                "width": n,
                "height": n,
            },
        )
        .prepare()
        .url
    )
    f = cache / f"{key}-{epoch}.jpg"
    if not f.exists():
        for delay in (0, 2, 8):
            time.sleep(delay)
            try:
                r = requests.get(u, timeout=60)
                if r.content.startswith(b"\xff\xd8"):
                    f.write_bytes(r.content)
                    break
            except requests.exceptions.RequestException:
                pass
        else:
            print("No image", key, epoch)
            return [key, epoch, x, y, width, n, "", "", u]
    img = cv.imread(str(f))
    assert img.shape == (n, n, 3)
    fill = round(float((img.min(axis=2) < 248).mean()), 4)
    print(key, epoch, fill, flush=True)
    return [
        key,
        epoch,
        x,
        y,
        width,
        n,
        fill,
        hashlib.sha256(f.read_bytes()).hexdigest(),
        u,
    ]


def get(cache, out, jobs):
    cache.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(3) as ex, out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            ["id", "layer", "X", "Y", "width", "pixels", "nonwhite", "sha256", "url"]
        )
        for row in ex.map(fetch, jobs):
            w.writerow(row)
            f.flush()


def rows(name):
    with (data / (name + ".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    cache, out = map(Path, sys.argv[1:3])
    jobs = [
        (r["id"], e, int(r["X"]), int(r["Y"]), 800, 2000, cache)
        for e in ("coast", "19")
        for r in rows("frames")
    ]
    get(cache, out, jobs)
