"""Inspect the bay and compare two fit results at a common display scale."""

import argparse
from pathlib import Path

from ..shoals.plate import bar, view
from ..tides import charts as c
from .run import figures, read


def plate(folder):
    folder.mkdir(exist_ok=True, parents=True)
    c.init(
        "SOUNDINGS     /     ADRIATIC SEA                                          FIELD CHECKS     01",
        "Mala Rina beach and two curved seabed patches",
        "Mala Rina from above, followed by Vela Nozdra and Oruda at a common scale. All three views use Croatian aerial photography.",
    )
    entries = [
        (
            "DRVENIK MALI     /     2011",
            "Mala Rina",
            figures / "Rina-2011",
            422,
            284,
            128,
            34,
            142,
            30,
            [
                "The dark patch tapers toward shore.",
                "The swimmer’s path across the seabed",
                "cannot be fixed from the previews.",
            ],
        ),
        (
            "KAPRIJE     /     2014–16",
            "Vela Nozdra",
            figures.parent / "shoals/O-2014-2016",
            500,
            500,
            48,
            43,
            94,
            10,
            [
                "The arc has an opening to the south.",
                "A buoy appears near the opening in",
                "an oblique photo of the same bay.",
            ],
        ),
        (
            "ORUDA     /     2014–16",
            "Southern shore",
            figures / "I29_A066-2014-2016",
            500,
            500,
            48,
            40,
            99,
            10,
            [
                "A short, smooth edge meets a larger",
                "patch. Extending it into a circle would",
                "give a misleading impression.",
            ],
        ),
    ]
    edges = {r["id"]: r for r in read("edges") if r["series"] == "2014-2016"}
    for i, (tag, name, k, x, y, w, lo, hi, m, notes) in enumerate(entries):
        left = 55 + 453 * i
        c.label(left, 198, tag, 17, c.teal, True)
        c.label(left, 229, name, 30, c.ink, True)
        view(str(k.resolve()), x, y, w, lo, hi, left, 280, 422, 0.25)
        bar(left + 19, 678, round(422 * m / w), m)
        if i:
            r = edges[["Nozdra", "I29_A066"][i - 1]]
            line = f"{r['fit_rays']} of 51 sampled directions retained"
        else:
            line = "Shoreline consistent with the video"
        c.label(left, 724, line, 19, c.teal, True)
        for j, t in enumerate(notes):
            c.label(left, 757 + 26 * j, t, 20, c.ink)
    c.g.line((55, 850, 1385, 850), fill=c.gray, width=2)
    c.label(
        55,
        867,
        "DGU Croatia   /   Otvorena dozvola      •      North up. Green-channel brightness shown with local contrast. These are aerial views.",
        18,
        c.muted,
    )
    c.im.save(folder / "comparison.png")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    plate(p.parse_args().folder)
