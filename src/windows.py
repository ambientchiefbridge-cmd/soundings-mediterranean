import math
from functools import lru_cache

import pyproj


def getxy(zone):
    return pyproj.Transformer.from_crs(4326, 32600 + zone, always_xy=True)


xy = lru_cache(None)(getxy)


def country(s):
    return {"TR": "Türkiye", "GR": "Greece", "Egypt": "Egypt", "Malta": "Malta"}.get(
        s.split(":")[0], s.split()[0]
    )


extra = [
    1865,
    1908,
    3492.1,
    3483,
    987,
    986,
    1176.1,
    1857,
    2963,
    3296,
    4000,
    3063,
    3314,
    3467,
    4211,
    4137,
    4163,
    4103,
    1966,
    3058,
    976,
    768,
    2157,
    3492.2,
    1866,
    987,
    985,
    3091,
    3144,
    3145,
    3486,
    683,
    2958,
    3088,
    3294,
    3074,
    3476,
    4151,
    3103,
    3934.1,
    3915.1,
    4237,
    1361,
    390,
    4138,
    1867,
    3498,
    3152,
    3213,
    3065,
    1967,
    3298,
    3299,
    2964,
    3057.3,
    397,
    398,
    404,
    405.1,
    380,
    383,
    385,
    428,
    1222,
    1507,
    1523,
    1524,
    1525,
    1536,
    4276,
    4278,
    4284,
    4285,
    642,
    707,
    1081.1,
    1372.2,
    1491.1,
    1864.1,
    1868,
    2095.1,
    2096.1,
    3322,
    4267,
    3062,
    1936,
]


def selected(r):
    return (
        (r[29] == "rs" or (r[29] == "r" and r[33]))
        and -5.8 < r[5] < 37
        and 30 < r[4] < 46
        and not (2364 < r[0] < 2930 and not r[0] in [2370, 2372, 2912, 2913])
        and r[0] != 2877
    ) or r[0] in extra


def readfile(path):
    import openpyxl

    return list(
        openpyxl.load_workbook(path, read_only=True, data_only=True)["PLACES"].values
    )


def selection(path):
    rows = readfile(path)
    sites = []
    for r in sorted(
        [r for r in rows[1:] if selected(r)],
        key=lambda r: (
            extra.index(r[0]) if r[0] in extra else 99 if r[33] else 100,
            r[0],
        ),
    ):
        lat, lon = r[4:6]
        zone = math.floor(lon / 6) + 31 - int(r[0] in [683, 1331, 1340, 1341])
        x, y = xy(zone).transform(lon, lat)
        sites.append(
            dict(
                id=str(r[0]),
                lat=lat,
                lon=lon,
                zone=zone,
                x=x,
                y=y,
                region=r[3],
                country=country(r[3]),
                grid="%d-%d-%d" % (zone, x // 100000, y // 100000),
            )
        )
    return sites
