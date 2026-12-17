"""Original definitions of the additional map requests. Use run.py for pinned replay."""

import sys
from pathlib import Path

from strip import get, rows, years


def run(cache, out):
    years.update(
        {
            "10": "ortofoto_2010",
            "13": "ortofoto_2013",
            "03": "ortofoto_2003",
            "98": "ortofoto_1998_1999",
            "22": "Mosaico_ortofoto_2022",
            "ikonos": "mosaico_Ikonos_2005",
        }
    )
    chosen = {
        "C01",
        "C04",
        "C12",
        "C17",
        "C25",
        "C26",
        "C29",
        "C30",
        "C31",
        "C34",
        "C35",
        "C37",
    }
    jobs = [
        (r["id"], d, int(r["X"]), int(r["Y"]), 480, 1200, cache / "img")
        for d in ["54", "97", "ikonos", "13"]
        for r in rows(out / "frames.csv")
        if r["id"] in chosen
    ]
    get(cache / "img", out / "earlier.csv", jobs)

    def job(k, e, x, y):
        return (
            k,
            e,
            x,
            y,
            112,
            1400 if e in ("coast", "06", "25", "19") else 700,
            cache / "micro",
        )

    dates = [
        "06",
        "25",
        "19",
        "16",
        "coast",
        "10",
        "13",
        "03",
        "98",
        "22",
        "97",
        "77",
        "68",
        "54",
        "ikonos",
    ]
    jobs = [
        job(r["id"], e, round(float(r["X"])) + 16, round(float(r["Y"])) + 20)
        for r in rows(out / "rings.csv")
        if r["id"] in ["C34_1", "C35_3", "C37_3", "C31_2"]
        for e in dates
    ]
    get(cache / "micro", out / "micro.csv", jobs)
    get(
        cache / "micro",
        out / "set.csv",
        [job("trio", e, 553650, 4351077) for e in dates],
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
