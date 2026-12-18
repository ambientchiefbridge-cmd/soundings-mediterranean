"""Design a colour-selected coastal sample. No site labels enter the selection."""

import hashlib
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2 as cv
import numpy as np
import requests
from pyproj import Transformer
from shapely.geometry import box

from ..survey_tables import rows, save

root = Path(__file__).resolve().parents[2]
data = root / "data/brink"
catalog = "https://eservices.dls.moi.gov.cy/arcgis/rest/services/BASEMAPS/"
products = {
    1963: "Imagery_Orthophoto_1963",
    1993: "Imagery_Orthophoto_1993",
    2014: "Imagery_Orthophoto_2014_10cm",
    2019: "Orthoimagery_2019_WebMercator",
}


def url(year, x, y, span, n):
    return (
        catalog
        + products[year]
        + f"/MapServer/export?bbox={x},{y},{x + span},{y + span}&bboxSR=32636&imageSR=32636&size={n},{n}&format=jpg&f=image"
    )


def grid(folder):
    w = json.loads((root / "data/windows.json").read_bytes())
    atlas = [
        box(r["X"], r["Y"] - 10240, r["X"] + 10240, r["Y"])
        for r in w
        if r["zone"] == 36
    ]
    p = json.loads(
        (root / "docs/hunt.html")
        .read_text(encoding="utf8")
        .split('<script id="data" type="application/json">')[1]
        .split("</script>")[0]
    )
    to_utm = Transformer.from_crs(4326, 32636, always_xy=True)
    pilot = [
        box(x - 500, y - 500, x + 500, y + 500)
        for x, y in [
            to_utm.transform(*r["coords"][::-1]) for r in p.values() if "coords" in r
        ]
    ]
    result = []
    for k, base in [("west", 570000), ("east", 586000)]:
        im = cv.imread(str(folder / (k + ".jpg")))
        for i in range(40):
            for j in range(39):
                y = 3867200 + j * 400
                x = base + i * 400
                b, g, r = cv.split(
                    im[3850 - j * 100 : 3950 - j * 100, 100 * i : 100 * i + 100].astype(
                        np.int16
                    )
                )
                water = ((b > r + 18) & (g > r + 7) & (r < 136)).sum()
                land = ((r > b + 12) & (r > 60)).sum()
                if min(land, water) < 650:
                    continue
                cell = box(x, y, x + 400, y + 400)
                a, h = [int(min(cell.distance(q) for q in s)) for s in (atlas, pilot)]
                result.append(
                    [
                        f"E{len(result) + 1:03}",
                        x,
                        y,
                        water,
                        land,
                        a,
                        h,
                        int(min(a, h) >= 100),
                    ]
                )
    save(
        folder / "grid.csv",
        ["id", "x", "y", "blue", "warm", "atlas_gap", "pilot_gap", "fresh"],
        result,
    )
    return rows(folder / "grid.csv")


def acquire(folder, jobs, table, download=False, *, link=url):
    def take(job):
        name, year, x, y, span, n = job
        u = link(year, x, y, span, n)
        p = folder / name
        p.parent.mkdir(exist_ok=True)
        if not p.exists() and download:
            for attempt in range(3):
                try:
                    res = requests.get(u, timeout=60)
                    res.raise_for_status()
                    im = cv.imdecode(
                        np.frombuffer(res.content, np.uint8), cv.IMREAD_COLOR
                    )
                    if im is None or im.shape[:2] != (n, n):
                        raise ValueError(name)
                    p.write_bytes(res.content)
                    break
                except (ValueError, requests.RequestException):
                    if attempt == 2:
                        raise
                    time.sleep(3 * (attempt + 1))
        return [
            name,
            year,
            x,
            y,
            span,
            n,
            hashlib.sha256(p.read_bytes()).hexdigest(),
            u,
        ]

    with ThreadPoolExecutor(3) as pool:
        save(
            folder / (table + ".csv"),
            ["file", "year", "x", "y", "span", "pixels", "sha256", "url"],
            pool.map(take, jobs),
        )


def prepare(folder, download):
    acquire(
        folder,
        [
            (k + ".jpg", 2014, x, 3867000, 16000, 4000)
            for k, x in [("west", 570000), ("east", 586000)]
        ],
        "index",
        download,
    )
    sites = grid(folder)
    acquire(
        folder,
        [
            (f"img/{r['id']}.jpg", 2014, int(r["x"]), int(r["y"]), 400, 1600)
            for r in sites
            if r["fresh"] == "1"
        ],
        "survey",
        download,
    )
