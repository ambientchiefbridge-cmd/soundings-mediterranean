"""Re-run the frozen Sentinel experiment in a scratch directory."""

import csv
import json
import os
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from windows import readfile

from acquire import get
from checks import baseline, db_of, pleiades, rotations, validate, xyz
from detect import array, layers, np, search
from maps import colors, crop, dump, generate

D = Path(__file__).resolve().parents[1] / "data"


def rows(name):
    with (D / name).open(encoding="utf8") as fh:
        return list(csv.DictReader(fh))


def collect(b):
    jobs = [
        (b, f, k) for f in b["fs"] + b.get("history", []) for k in ("B02", "B03", "B08")
    ]
    with ThreadPoolExecutor(4) as pool:
        if not all(pool.map(get, jobs)):
            raise RuntimeError("Incomplete tile set for " + b["key"])


def space(peaks):
    # Combine all windows before removing peaks within 300 m of a stronger fit.
    ordered = sorted(peaks, key=lambda m: -m["score"])
    if not ordered:
        return []
    tree = db_of([(m["lat"], m["lon"]) for m in ordered])
    keep = np.ones(len(peaks), bool)
    out = []
    for i, m in enumerate(ordered):
        if keep[i]:
            out.append(m)
            keep[tree.query_ball_point(tree.data[i], 300)] = False
    return out


def iunca():
    b = json.loads((D / "iunca.json").read_text())
    collect(b)
    g = []
    for f in b["fs"]:
        z, water, _ = layers(b, f)
        g.append([crop(v, 915, 373, 80) for v in (z, water, array(b, f, "B03"))])
    v, w, c = zip(*g[:3])
    dump(
        "tiles/L1.webp",
        np.hstack(
            [
                colors(np.median(v, 0), np.sum(w, 0) >= 2, np.median(c, 0)),
                *[colors(*q) for q in g],
            ]
        ),
    )


def main():
    parser = ArgumentParser(description=__doc__)
    arg = parser.add_mutually_exclusive_group()
    arg.add_argument(
        "--all",
        action="store_true",
        help="Download several GB and scan all 387 windows",
    )
    arg.add_argument(
        "--window", default="36-3-40-0-1", help="window key from windows.json"
    )
    arg.add_argument(
        "--iunca", action="store_true", help="produce the separate literature case only"
    )
    parser.add_argument(
        "--ports", type=Path, help="AncientPorts.xlsx for proximity controls"
    )
    parser.add_argument(
        "--gazetteer", type=Path, help="Pleiades GIS zip for second cross-check"
    )
    parser.add_argument("--out", type=Path, default=Path("scratch"))
    opts = parser.parse_args()
    db = None
    gaz = None
    if opts.ports:
        sites = [
            r
            for r in readfile(opts.ports)[1:]
            if type(r[4]) in (int, float)
            and type(r[5]) in (int, float)
            and 27 < r[4] < 48
            and -10 < r[5] < 41
        ]
        db = db_of([r[4:6] for r in sites])
    if opts.gazetteer:
        pl = pleiades(opts.gazetteer)
        gaz = db_of(pl)
    opts.out.mkdir(parents=True, exist_ok=True)
    os.chdir(opts.out)
    for d in ["chips", "tiles", "results"]:
        Path(d).mkdir(exist_ok=True)
    if opts.iunca:
        return iunca()
    blocks = [
        b
        for b in json.loads((D / "windows.json").read_text())
        if opts.all or b["key"] == opts.window
    ]
    if not blocks:
        parser.error("Unknown window")
    all_peaks = []
    priority = rows("matches.csv")
    refs = rows("references.csv")
    for b in blocks:
        collect(b)
        res = search(b)
        k = b["key"]
        print(k, res["centres"], len(res["matches"]), flush=True)
        if res["centres"] != b["centres"] or len(res["matches"]) != b["peaks"]:
            print("Counts differ from release", k)
        all_peaks.extend([dict(m, key=k) for m in res["matches"]])
        Path("results", k + ".json").write_text(json.dumps(res))
        generate(
            b, [(r["id"], int(r["x"]), int(r["y"])) for r in refs if r["window"] == k]
        )
        # Recheck release fits. A one-window run cannot perform global suppression.
        ms = [
            dict(
                index=int(r["id"][1:]),
                x=int(r["x"]),
                y=int(r["y"]),
                w=int(r["width_px"]),
                a=float(r["angle_rad"]),
                f=float(r["flare"]),
                lat=float(r["lat"]),
                lon=float(r["lon"]),
            )
            for r in priority
            if r["window"] == k
        ]
        if not ms:
            continue
        generate(b, [("M" + str(m["index"]), m["x"], m["y"]) for m in ms], b["history"])
        for f in b["history"]:
            for m, c in zip(ms, validate(b, f, ms)):
                m[f["date"][:4]] = c
        passed = [m for m in ms if all((m[y]["q"] or 0) >= 8 for y in ["2021", "2019"])]
        if passed:
            for m, p in zip(
                passed, zip(*(rotations(b, f, passed) for f in b["history"]))
            ):
                m["rotations"] = p
        if db is not None:
            for m, c in zip(ms, baseline(b, ms, db)):
                d, j = db.query(xyz(m["lat"], m["lon"]))
                m.update(c, port=str(sites[j][0]), distance=round(d))
        if gaz is not None:
            for m in ms:
                d, j = gaz.query(xyz(m["lat"], m["lon"]))
                m.update(pleiades=pl[j][2], pleiades_m=round(d))
        Path("results", k + "-checks.json").write_text(json.dumps(ms))
    if opts.all:
        ps = space(all_peaks)
        Path("peaks.json").write_text(json.dumps(ps))
        print(
            "Spaced",
            len(ps),
            "priority",
            sum(m["score"] >= 20 and min(x or 0 for x in m["scores"]) >= 8 for m in ps),
        )


if __name__ == "__main__":
    main()
