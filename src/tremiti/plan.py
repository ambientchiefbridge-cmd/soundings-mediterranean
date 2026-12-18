"""Gargano and the Tremiti Islands, archived national imagery and Salento records."""

import hashlib
import json

import numpy as np
from scipy.spatial import cKDTree

from ..furno.plan import acquire, catalog, root
from ..furno.plan import sources as earlier
from ..furno.shelf import load
from ..survey_tables import save


def near(cache, old):
    x, y, z, *_ = load(cache / "gargano.nc")
    m = np.isfinite(z) & (z < 0)
    tree = cKDTree(np.column_stack((x[m], y[m])))
    out = []
    for k, x, y, n in catalog(old):
        if 4595000 < y < 4700000 and 520000 < x < 649000:
            r = tree.query((x, y))[0]
            if r <= 200:
                out.append(
                    (
                        k,
                        x,
                        y,
                        n,
                        round(r, 2),
                        int(x // 1000) * 1000,
                        int(y // 1000) * 1000,
                    )
                )
    return out


def national(y, x, n, span, pix):
    layer = ("bn_" if y < 2000 else "colore_") + str(y)[-2:]
    return f"https://wms.pcn.minambiente.it/ogc?map=/ms_ogc/WMS_v1.3/raster/ortofoto_{layer}.map&SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=OI.ORTOIMMAGINI.{y}.33&STYLES=&CRS=EPSG:32633&BBOX={x},{n},{x + span},{n + span}&WIDTH={pix}&HEIGHT={pix}&FORMAT=image/jpeg"


def jobs(a):
    return [
        (f"n{u}_{v}_{yr}.jpg", yr, u - 200, v - 200, 1400, 2000)
        for yr in (2012, 2006, 2000)
        for u, v in sorted({r[-2:] for r in a})
    ]


data = root / "data/tremiti"
sources = {
    **{p: earlier[p] for p in ("caves.html", "speleo.json")},
    "gargano.nc": "https://erddap.emodnet.eu/erddap/griddap/bathymetry_dtm_2024.nc?elevation[(41.38):1:(42.50)][(15.25):1:(16.85)],interpolation_flag[(41.38):1:(42.50)][(15.25):1:(16.85)],value_count[(41.38):1:(42.50)][(15.25):1:(16.85)],cdi_index[(41.38):1:(42.50)][(15.25):1:(16.85)]",
    "sub.pdf": "https://www.speleosubtek.com/app/download/5529584651/LA+GROTTA+SOTTOMARINA+DELLE+CORVINE.pdf?t=1631522017",
    "survey.pdf": "https://www.speleosubtek.com/app/download/5529583251/Le+grotte+marine+del+Salento.doc.pdf?t=1631522017",
    "study.pdf": "https://ese-journals.unisalento.it/index.php/thalassiasal/article/download/i15910725v29supp39/1971",
    "prospect.pdf": "https://s736caa7b9cbc9152.jimcontent.com/download/version/1737448705/module/7591987551/name/Speleosub%20e%20ricerca%20scientifica.pdf",
}

sources.update(
    {
        "elev.tif": "https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/15s/15s_surface_elev_gtif/ETOPO_2022_v1_15s_N45E015_surface.tif",
        "sid.tif": "https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/15s/15s_surface_sid_gtif/ETOPO_2022_v1_15s_N45E015_surface_sid.tif",
    }
)
sources.update(
    {
        "cores.pdf": "https://www.sibm.it/congressi/36/sibm-xxxvii-grosseto-5-12-giugno-2006pdf",
        "tardigrades.pdf": "https://www.sibm.it/congressi/37/sibm-xxxviii-santa-margherita-ligure-ge-28-maggio-2-giugno-2007pdf",
        "traces.pdf": "https://disci.unibo.it/it/ricerca/pubblicazioni-e-attivita-editoriale/riviste/ocnus-quaderni-scuola-specializzazione-beni-archeologici/ocnus-online/ocnus-volume-27-2019/unibo.tiles.links_attachments/6c3915cb0eed492dace3fa4b4655fa8c/@@objects-download/00712c9e4ae34623898c91e40f08bc9e/file/O_27_Tremiti.pdf",
    }
)


def documents(folder):
    items = []
    for k, v in sources.items():
        items.append([k, hashlib.sha256((folder / k).read_bytes()).hexdigest(), v])
    save(folder / "sources.csv", ["file", "sha256", "url"], items)
    refs = {k: (x, y) for k, x, y, _ in catalog(folder) if k in (994, 520, 1624, 1722)}
    tags = metadata(folder)
    out = []
    for k, (x, y) in refs.items():
        for j, (e, n) in refs.items():
            if k < j:
                out.append(
                    [
                        k,
                        j,
                        tags[k]["data ultim"],
                        tags[j]["data ultim"],
                        round(np.hypot(x - e, y - n), 1),
                    ]
                )
    save(
        folder / "separation.csv",
        ["pu", "other", "updated", "updated_other", "separation_m"],
        out,
    )


def metadata(folder):
    fs = json.loads((folder / "speleo.json").read_bytes())["features"]
    return {
        int(r["properties"]["codice"][3:]): r["properties"]
        for r in fs
        if r["properties"]["codice"][3:].isdigit()
    }


def frames(folder, download):
    a = near(folder, folder)
    acquire(folder, jobs(a), "national", download, link=national)
    return a


sources["climbers.pdf"] = "https://www.gsb-usb.it/sottoterra/039.pdf"


def island(folder, download):
    acquire(
        folder,
        [
            (f"p{yr}.jpg", yr, 561000, 4674000, 1400, 2000)
            for yr in (2012, 2006, 2000, 1994)
        ],
        "pianosa",
        download,
        link=national,
    )
