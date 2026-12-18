"""Puglia photo sample in UTM 33 north."""

import hashlib
import html
import json
import re
from pathlib import Path

import cv2 as cv
import numpy as np
import requests
from pyproj import Transformer
from shapely.geometry import box

from ..brink.plan import acquire
from ..survey_tables import rows, save

root = Path(__file__).resolve().parents[2]
data = root / "data/furno"
bases = {"Ion": (732000, 4452000), "West": (716000, 4452000), "Adr": (726000, 4500000)}
years = [1997, 2006, 2010, 2011, 2013, 2015, 2016, 2019, 2022, 2023]
server = "https://webapps.sit.puglia.it/arcgis/rest/services/BaseMaps/Ortofoto"


def url(y, x, n, span, pix):
    crs = "" if span == 1800 else "&bboxSR=32633&imageSR=32633"
    return (
        server
        + str(y)
        + f"/ImageServer/exportImage?bbox={x},{n},{x + span},{n + span}{crs}&size={pix},{pix}&format=jpg&f=image"
    )


def grid(folder):
    w = json.loads((root / "data/windows.json").read_bytes())
    atlas = [
        box(r["X"], r["Y"] - 10240, r["X"] + 10240, r["Y"])
        for r in w
        if r["zone"] == 33
    ]
    result = []

    def ct(m):
        return m.reshape(32, 125, 32, 125).mean(axis=(1, 3))

    for k, (x0, y0) in bases.items():
        a = cv.imread(str(folder / (k + ".jpg")))
        b, g, r = cv.split(a.astype(np.int16))
        water = ct((b > r + 12) & (g > r + 9) & (r < 135))
        land = ct((r > b + 10) & (r > 55))
        ok = (water > 0.15) & ((land > 0.045) | ((land > 0.0025) & (water > 0.8)))
        for i, j in zip(*np.where(ok)):
            x, y = x0 + int(j) * 500, y0 + int(31 - i) * 500
            gap = min(box(x, y, x + 500, y + 500).distance(z) for z in atlas)
            result.append(
                [
                    f"{k[0]}{len(result) + 1:03}",
                    x,
                    y,
                    round(water[i, j], 6),
                    round(land[i, j], 6),
                    int(gap),
                ]
            )
    save(folder / "grid.csv", ["id", "x", "y", "water", "warm", "atlas_gap"], result)
    return rows(folder / "grid.csv")


def inputs(folder, download):
    def fetch(name, jobs):
        acquire(folder, jobs, name, download, link=url)

    fetch(
        "overview",
        [(k + ".jpg", 2019, x, y, 16000, 4000) for k, (x, y) in bases.items()],
    )
    fetch(
        "reference",
        [
            (f"{year}.jpg", year, 743700, 4461000, 1800, 2250)
            for year in [1997, 2006, 2013, 2019, 2023]
        ],
    )
    fetch(
        "head", [(f"A{year}.jpg", year, 744660, 4461400, 480, 1920) for year in years]
    )
    cells = grid(folder)
    for year in [2019, 2016, 2022]:
        fetch(
            str(year),
            [
                (f"img/{r['id']}-{year}.jpg", year, int(r["x"]), int(r["y"]), 500, 1000)
                for r in cells
            ],
        )


def catalog(folder):
    to = Transformer.from_crs(4326, 32633, always_xy=True)
    s = (folder / "caves.html").read_text(encoding="utf8")
    entries = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", s, re.DOTALL):
        cells = [
            html.unescape(re.sub("<[^>]+>", "", v)).strip()
            for v in re.findall(r"<td[^>]*>(.*?)</td>", r, re.DOTALL)
        ]
        if len(cells) < 8 or not cells[0].isdigit():
            continue
        try:
            lon, lat = (float(t.replace(",", ".")) for t in cells[6:8][::-1])
        except ValueError:
            continue
        if not (14 < lon < 19 and 39 < lat < 43):
            continue
        entries.append((int(cells[0]), *to.transform(lon, lat), cells[3]))
    return list(dict.fromkeys(entries))


anchors = [106, 117, 121, 329, 508, 519, 520, 525, 970, 972]


def origin(x, y):
    return int(x // 50) * 50 - 750, int(y // 50) * 50 - 750


def cluster(folder, download):
    jobs = [
        (f"pu{k}_{year}.jpg", year, *origin(x, y), 1500, 3000)
        for k, x, y, _ in catalog(folder)
        if k in anchors
        for year in (2006, 2019, 2022)
    ]
    acquire(folder, jobs, "cluster", download, link=url)


def focus(folder, download):
    jobs = [
        (f"{k}{year}.jpg", year, x, y, 1200, 3000)
        for k, x, y in [("Uluzzo", 751500, 4448550), ("Testa", 741650, 4507350)]
        for year in [1997, 2006, 2016, 2019, 2022, 2023]
    ]
    acquire(folder, jobs, "focus", download, link=url)


tiles = [
    [738000, 4460000],
    [746000, 4460000],
    [738000, 4452000],
    [746000, 4452000],
    [730000, 4460000],
    [726000, 4508000],
    [734000, 4508000],
    [730000, 4452000],
    [722000, 4452000],
    [738000, 4444000],
    [742000, 4504000],
    [746000, 4444000],
]


def render(x, y, n):
    return (
        "https://wms.pcn.minambiente.it/ogc?map=/ms_ogc/WMS_v1.3/servizi-LiDAR/AMP_LiDAR_Multibeam_Puglia.map&SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=EL.LIDAR.PUGLIA.4x4.TERRAMARE&STYLES=&CRS=EPSG:32633&"
        + f"BBOX={x},{y},{x + n},{y + n}&WIDTH={n // 4}&HEIGHT={n // 4}&FORMAT=image/png"
    )


sources = {
    "vectors.zip": "https://www.comune.portocesareo.le.it/ocmultibinary/download/4291/106037/1/8de206b2da75bcd22c100aee5a0b0d19.zip/file/Batimetria_Vettoriale_Comune_Porto_Cesareo.zip",
    "sonar.pdf": "https://www.comune.portocesareo.le.it/ocmultibinary/download/4291/106037/1/7958ccb0b372452f460a1961d21cdf97.pdf/file/Relazione_Multibeam_SSS_Porto_Cesareo.pdf",
    "caves.html": "https://catasto.fspuglia.it/2026/04/01/elenco-cavita-naturali/",
    "shelf.nc": "https://erddap.emodnet.eu/erddap/griddap/bathymetry_dtm_2024.nc?elevation[(39.93):1:(41.03)][(17.33):1:(18.38)],interpolation_flag[(39.93):1:(41.03)][(17.33):1:(18.38)],value_count[(39.93):1:(41.03)][(17.33):1:(18.38)],cdi_index[(39.93):1:(41.03)][(17.33):1:(18.38)]",
    "cape.nc": "https://erddap.emodnet.eu/erddap/griddap/bathymetry_dtm_2024.nc?elevation[(39.60):1:(40.24)][(18.05):1:(18.82)],interpolation_flag[(39.60):1:(40.24)][(18.05):1:(18.82)],value_count[(39.60):1:(40.24)][(18.05):1:(18.82)],cdi_index[(39.60):1:(40.24)][(18.05):1:(18.82)]",
    "monopoli.nc": "https://erddap.emodnet.eu/erddap/griddap/bathymetry_dtm_2024.nc?elevation[(40.7):1:(41.30)][(17.00):1:(17.80)],interpolation_flag[(40.7):1:(41.30)][(17.00):1:(17.80)],value_count[(40.7):1:(41.30)][(17.00):1:(17.80)],cdi_index[(40.7):1:(41.30)][(17.00):1:(17.80)]",
    "early.pdf": "https://hrcak.srce.hr/file/153814",
    "county.pdf": "https://media.fupress.com/files/pdf/24/13324/36945",
    "port.png": "https://wms.pcn.minambiente.it/ogc?map=/ms_ogc/WMS_v1.3/servizi-LiDAR/AMP_LiDAR_Multibeam_Puglia.map&SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=EL.LIDAR.PUGLIA.4x4.TERRAMARE&STYLES=&CRS=EPSG:32633&BBOX=745100,4459300,747100,4461300&WIDTH=500&HEIGHT=500&FORMAT=image/png",
}
sources["speleo.json"] = (
    "https://wms.qgiscloud.com/catasto_fsp/Catasto_Cavita_Puglia_2025?SERVICE=WFS&VERSION=1.1.0&REQUEST=GetFeature&TYPENAME=naturali&OUTPUTFORMAT=GeoJSON&SRSNAME=EPSG:4326"
)
sources.update({f"t{k}.png": render(x, y, 8000) for k, (x, y) in enumerate(tiles, 1)})


def ancillary(folder, download):
    records = []
    for name, src in sources.items():
        p = folder / name
        if not p.exists() and download:
            res = requests.get(src, timeout=120)
            res.raise_for_status()
            p.write_bytes(res.content)
        records.append([name, hashlib.sha256(p.read_bytes()).hexdigest(), src])
    save(folder / "sources.csv", ["file", "sha256", "url"], records)


other = [
    105,
    914,
    108,
    110,
    915,
    111,
    919,
    112,
    925,
    926,
    927,
    150,
    940,
    1541,
    947,
    113,
    136,
    934,
    135,
    139,
    930,
    931,
    116,
    123,
]


def later(folder):
    entries = catalog(folder)
    for code in other:
        loc = sorted((round(x), round(y)) for k, x, y, _ in entries if k == code)
        if loc:
            yield code, *loc[0]


def compare(folder, download):
    jobs = [
        (f"cliff{k}_{yr}.jpg", yr, x - 150, y - 150, 300, 600)
        for k, x, y in later(folder)
        for yr in (2006, 2019, 2022)
    ]
    acquire(folder, jobs, "cliff", download, link=url)


def audit(folder, download):
    acquire(
        folder,
        [
            (f"Castro{yr}.jpg", yr, 792000, 4433100, 1400, 2800)
            for yr in [2006, 2019, 2022]
        ],
        "castro",
        download,
        link=url,
    )
