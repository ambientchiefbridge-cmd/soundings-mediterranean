"""Look for position-specific records of fieldwork near the ridge and at the western tombolo."""

import sys, json, requests
from pathlib import Path
from urllib.parse import urlencode
from shapely.geometry import shape, LineString, Point
import math


def urls():
    for zone, x, y, size, sites in [
        ("Lavezzu", 1224353, 6047827, 1400, ["9400591", "9402015"]),
        ("West", 954900, 6223280, 1700, ["9301613"]),
        ("Giens", 957000, 6218860, 460, ["9301613"]),
    ]:
        names = ["n2000_dhff_fr" + k + "_observations_aamp_pt" for k in sites] + [
            "ebqi_2025_gisp_ofb_pt"
        ]
        if zone != "Lavezzu":
            names += [
                "n2000_dhff_fr9301613_biocenose_aamp_pt",
                "n2000_dhff_fr9301613_biocenose_aamp_pol",
            ]
        for name in names:
            q = dict(
                service="WFS",
                version="1.0.0",
                request="GetFeature",
                typeName="habitat:eco_med_" + name + "_3857",
                outputFormat="application/json",
                srsName="EPSG:2154",
                bbox=",".join(
                    str(n)
                    for n in (x - size, y - size, x + size, y + size, "EPSG:2154")
                ),
            )
            yield zone, name, "https://wxs.ofb.fr/geoserver/habitat/ows?" + urlencode(q)


def get(item, folder):
    zone, name, url = item
    path = folder / (zone + "_" + name)
    if not path.exists():
        r = requests.get(url, timeout=75)
        r.raise_for_status()
        if "features" not in r.json():
            raise ValueError("unexpected format")
        path.write_bytes(r.content)
    return json.loads(path.read_bytes())["features"]


a = math.radians(142.475)
ridge = LineString(
    [
        (1224353.076 + s * math.cos(a), 6047827.189 + s * math.sin(a))
        for s in [-18.749, 18.749]
    ]
)
refs = {
    "Lavezzu": ridge,
    "West": Point(954895, 6223260),
    "Giens": Point(957066.528, 6218833.745),
}
if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True, parents=True)
    for item in urls():
        try:
            fs = get(item, folder)
            ordered = sorted(
                [
                    (shape(f["geometry"]).distance(refs[item[0]]), i)
                    for i, f in enumerate(fs)
                ]
            )
            print(
                item[:2],
                len(fs),
                [round(d, 1) for d, i in ordered[:3]],
                str(fs[ordered[0][1]]["properties"])[:245] if fs else "",
                flush=True,
            )
        except Exception as e:
            print(str(e)[:120], flush=True)
