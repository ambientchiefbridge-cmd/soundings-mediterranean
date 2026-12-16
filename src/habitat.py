"""Count nominal edge, inner and outer samples overlapping mapped Posidonia. Live query."""

import requests, json, numpy as np, pyproj, cv2, sys
from pathlib import Path
from replay import D, rows
from kernel import geometry, proj

byKey = {b["key"]: b for b in json.loads((D / "windows.json").read_text())}
url = "https://services7.arcgis.com/5pKbptIoe9eadvgQ/arcgis/rest/services/Posidonia_oceanica_2022/FeatureServer/1/query"


def chk(m):
    i = m["index"]
    b = byKey[m["key"]]
    to = pyproj.Transformer.from_crs(4326, 32600 + b["zone"], always_xy=True)
    geo = Path("scratch") / f"grass{i}.json"
    if not geo.exists():
        r = requests.get(
            url,
            params=dict(
                f="geojson",
                geometry=f"{m['lon']},{m['lat']}",
                geometryType="esriGeometryPoint",
                inSR=4326,
                distance=220,
                units="esriSRUnit_Meter",
                returnGeometry="true",
                outFields="FID,map_id",
                outSR=4326,
                maxAllowableOffset=0.00002,
            ),
            timeout=25,
        )
        if r.ok and "features" in r.json():
            geo.write_bytes(r.content)
        else:
            raise ValueError(r.text[:120])
    ps = []

    def mk(ring):
        u, v = to.transform(*np.array(ring).T)
        return np.float32(
            np.stack(
                [u - b["X"] - 10 * m["x"] - 5, v - b["Y"] + 10 * m["y"] + 5], axis=1
            )
        )

    for feature in json.loads(geo.read_text())["features"]:
        a = feature["geometry"]
        for poly in [a["coordinates"]] if a["type"] == "Polygon" else a["coordinates"]:
            if len(poly[0]) >= 3:
                ps.append([mk(p) for p in poly if len(p) >= 3])
    if not ps:
        print(i, "No polygons returned here. Coverage may be absent.")
        return

    def dp(q):
        xy = float(q[0]), float(q[1])
        return max(
            min(
                [cv2.pointPolygonTest(p[0], xy, True)]
                + [-cv2.pointPolygonTest(h, xy, True) for h in p[1:]]
            )
            for p in ps
        )

    samples = geometry(m["w"], m["f"])[1]
    X, Y = proj(samples, 0, 0, m["a"])
    pts = np.stack([X * 10, -Y * 10], axis=-1)
    distances = [[dp(q) for q in arm.reshape(-1, 2)] for arm in pts]
    print(
        i,
        [sum(x >= 0 for x in d) for d in distances],
        [sum(x >= -15 for x in d) for d in distances],
        round(max(distances[0]), 1),
        flush=True,
    )


if __name__ == "__main__":
    Path("scratch").mkdir(exist_ok=True)
    ids = sys.argv[1:] or ["M1616", "M849", "M522", "M425"]
    print(
        "ID, overlap [edge, inner, outer], within 15 m or inside, max signed edge distance in m"
    )
    for r in rows("matches.csv"):
        if r["id"] in ids:
            chk(
                dict(
                    index=r["id"][1:],
                    key=r["window"],
                    x=int(r["x"]),
                    y=int(r["y"]),
                    w=int(r["width_px"]),
                    a=float(r["angle_rad"]),
                    f=float(r["flare"]),
                    lon=float(r["lon"]),
                    lat=float(r["lat"]),
                )
            )
