import sys
from pathlib import Path

from strip import get, years


def run(folder, out):
    years.update(
        {
            "10": "ortofoto_2010",
            "13": "ortofoto_2013",
            "03": "ortofoto_2003",
            "98": "ortofoto_1998_1999",
            "22": "Mosaico_ortofoto_2022",
        }
    )
    jobs = []
    for k, x, y in [
        ("Palmavera", 435932, 4494078),
        ("Acqua", 431804, 4500505),
        ("Carru", 432024, 4500309),
    ]:
        for e in ["coast", "19", "06", "54", "68", "25", "97", "10", "16", "13", "77"]:
            jobs.append(
                (k, e, x + 24, y + 28, 160, 2000 if e == "coast" else 800, folder)
            )
    get(folder, out / "towers.csv", jobs)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
