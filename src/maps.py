from detect import array, cv2, layers, np

LAND = np.array(
    [
        [24, 40, 46],
        [75, 81, 72],
        [136, 128, 102],
        [177, 157, 121],
        [213, 191, 151],
        [245, 230, 204],
    ]
)
WATER = np.array(
    [
        [3, 23, 39],
        [5, 47, 67],
        [4, 78, 102],
        [7, 121, 147],
        [29, 163, 172],
        [92, 201, 194],
        [174, 226, 207],
        [253, 241, 201],
        [255, 254, 243],
    ]
)


def curve(zs, cols):
    return np.array([np.interp(np.arange(-100, 5001), zs, v) for v in cols.T]).T.astype(
        "uint8"
    )


wetL = curve([-70, -10, 35, 85, 150, 240, 360, 580, 1000], WATER)
dryL = curve([0, 310, 770, 1400, 2200, 4200], LAND)


def colors(v, wet, soil):
    a = np.where(
        wet[:, :, None],
        wetL[np.clip(v.astype(int), -100, 5000) + 100],
        dryL[np.clip(soil.astype(int), 0, 5000) + 100],
    )
    a[soil == 0] = [14, 21, 29]
    return a


def crop(a, x, y, r=40):
    n = r * 2 + 1
    z = np.zeros((n, n), a.dtype)
    x = int(x)
    y = int(y)
    l = max(x - r, 0)
    t = max(y - r, 0)
    R = min(x + r + 1, a.shape[1])
    B = min(y + r + 1, a.shape[0])
    if B > t and R > l:
        z[t - y + r : B - y + r, l - x + r : R - x + r] = a[t:B, l:R]
    return z


def dump(path, img):
    # Keep discrete pixel values in lossless webp
    cv2.imwrite(str(path), img[:, :, ::-1], [cv2.IMWRITE_WEBP_QUALITY, 101])


def generate(s, todo, extra=None):
    groups = [[] for _ in todo]
    for f in s["fs"][:3] + (extra or []):
        signal, water, ref = layers(s, f)
        soil = array(s, f, "B03")
        for (key, x, y), group in zip(todo, groups):
            group.append([crop(z, x, y) for z in (signal, water, soil)])
    for (key, x, y), group in zip(todo, groups):
        sig, sea, g = zip(*group[:3])
        layers0 = [colors(np.median(sig, 0), np.sum(sea, 0) >= 2, np.median(g, 0))]
        layers0.extend([colors(*z) for z in group])
        dump("tiles/" + key + ".webp", np.hstack(layers0))
