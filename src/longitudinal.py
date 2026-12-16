"""Repeat at frozen geometry, two seasonal slots for six more years."""

import csv
import json
import os
import sys
from pathlib import Path

from replay import D, collect, rows

from checks import validate
from maps import array, colors, crop, dump, layers, np


def run():
    scenes = json.loads((D / "additional-scenes.json").read_text())
    base = {b["key"]: b for b in json.loads((D / "windows.json").read_text())}

    def expand(r):
        return dict(
            id=r["id"],
            window=r["window"],
            x=int(r["x"]),
            y=int(r["y"]),
            a=float(r["angle_rad"]),
            w=int(r["width_px"]),
            f=float(r["flare"]),
        )

    ms = [
        expand(r)
        for r in rows("matches.csv")
        if int(r["shortlist"])
        or r["id"] in ("M841", "M522", "M137", "M650", "M302", "M41", "M66", "M370")
    ]
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "scratch")
    target.mkdir(exist_ok=True, parents=True)
    os.chdir(target)
    Path("chips").mkdir(exist_ok=True)
    Path("time").mkdir(exist_ok=True)
    recs = []
    for key, fs in scenes.items():
        b = dict(base[key], fs=fs, history=[])
        collect(b)
        group = [m for m in ms if m["window"] == key]
        frames = [[] for m in group]
        for f in fs:
            v, w, _ = layers(b, f)
            green = array(b, f, "B03")
            for m, z, ch in zip(group, validate(b, f, group), frames):
                ch.append(colors(*(crop(h, m["x"], m["y"]) for h in (v, w, green))))
                recs.append(
                    dict(
                        id=m["id"],
                        date=f["date"],
                        window=key,
                        scene=f["id"],
                        q=z["q"],
                        minimum_samples=z["n"],
                        passed=int((z["q"] or 0) >= 8),
                    )
                )
        for m, panels in zip(group, frames):
            dump("time/" + m["id"] + ".webp", np.hstack(panels))
    with open("additional-tests.csv", "w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=recs[0])
        writer.writeheader()
        writer.writerows(recs)


if __name__ == "__main__":
    run()
