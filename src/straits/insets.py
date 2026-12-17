from images import years
from pyproj import Transformer
from selectors_coast import Path, csv, get, sys


def run(cache, out):
    years.update(
        {"ctr": "CTR_1994_2000_GB", "10": "ortofoto_2010", "13": "ortofoto_2013"}
    )
    trans = Transformer.from_crs(7791, 4326, always_xy=True)
    rows = {r["id"]: r for r in csv.DictReader((out / "candidates.csv").open())}
    jobs = []
    for key in ["N016_2", "N080_2", "N001_1", "N073_1", "N076_3", "N084_2"]:
        r = rows[key]
        x = round(float(r["X"]))
        y = round(float(r["Y"]))
        print(key, trans.transform(x, y), flush=True)
        for e in ["coast", "25", "97", "06", "16", "10", "68", "54", "ctr"]:
            size, n = (
                (2000, 1440) if e == "ctr" else (192, 2400 if e == "coast" else 960)
            )
            off = 0 if e == "ctr" else 35
            jobs.append((key, e, x + off, y + off, size, n, cache))
    get(cache, out / "insets.csv", jobs)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
