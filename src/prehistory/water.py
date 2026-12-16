from pyproj import Transformer
import rasterio as rio, numpy as np

inv = Transformer.from_crs(3765, 4326, always_xy=True)


def testpoints(q, s, img):

    vals = []
    for a in q:
        if "length" in a:
            da = np.radians(a["angle"])
            dx, dy = np.cos(da), -np.sin(da)
            dist = np.linspace(-0.46, 0.46, 9) * a["length"]
        else:
            phi = np.arange(9) * np.pi / 4
            dx, dy = np.cos(phi), np.sin(phi)
            dist = np.array([0] + [0.88 * a["radius"]] * 8)
        vals.extend(zip(a["X"] + dist * dx, a["Y"] + dist * dy))
    lon, lat = inv.transform(*np.array(vals).T)
    ans = np.zeros(len(lon), "uint8")
    for i in (12, 15, 18):
        u = (lon >= i) & (lon < i + 3)
        if u.sum() == 0:
            continue
        with rio.open(s / f"wc{i}.tif") as rd:
            ans[u] = np.array(list(rd.sample(zip(lon[u], lat[u]), indexes=1)))[:, 0]
    seen = []
    for a, w in sorted(zip(q, ans.reshape(-1, 9)), key=lambda p: p[0]["key"]):
        a["wc"] = int(w[4 if "length" in a else 0])
        a["nwater"] = int((w == 80).sum())
        a["passwater"] = bool(w[4 if "length" in a else 0] == 80 and a["nwater"] >= 8)
        a0 = img(a["key"])
        x, y = [round(a[v] if "length" in a else 2 * a[v] + 0.5) for v in ["x", "y"]]
        box = a0[max(0, y - 19) : y + 20, max(0, x - 19) : x + 20]
        p = np.percentile(box[:, :, 2], 95)
        a["red95"] = round(float(p), 1)
        a["light"] = round(float(np.median(box[:, :, 1])), 1)
        a["priority"] = bool(a["passwater"] and p < 120 and a["light"] >= 58)
        seen.append(a)
    return seen
