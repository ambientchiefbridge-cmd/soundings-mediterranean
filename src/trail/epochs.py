import sys
from pathlib import Path

from lag import base

sys.path.insert(0, str(base / "src/cape"))
from strip import get, years


def run(folder, out):
    years.update(
        {
            "10": "ortofoto_2010",
            "13": "ortofoto_2013",
            "ikonos": "mosaico_Ikonos_2005",
            "22": "Mosaico_ortofoto_2022",
            "03": "ortofoto_2003",
        }
    )
    jobs = []
    for k, x, y in [("mouth", 457080, 4396500), ("inlet", 456625, 4396230)]:
        for e in [
            "40",
            "54",
            "68",
            "77",
            "97",
            "03",
            "ikonos",
            "06",
            "10",
            "13",
            "16",
            "19",
            "coast",
            "22",
            "25",
        ]:
            jobs.append((k, e, x, y, 560, 1600, folder))
    get(folder, out / "history.csv", jobs)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
