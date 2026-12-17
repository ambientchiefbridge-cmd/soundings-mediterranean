from images import years
from selectors_coast import Path, get, sys


def run(cache, out):
    years.update(
        {
            "97i": "ortofoto_1997",
            "98": "ortofoto_1998_1999",
            "03": "ortofoto_2003",
            "04": "ortofoto_2004",
            "06i": "Mosaico_ortofoto_2006",
            "10": "ortofoto_2010",
            "13": "ortofoto_2013",
            "22i": "Mosaico_ortofoto_2022",
            "13u": "Mosaico_ortofoto_2013_CU",
            "10u": "Mosaico_ortofoto_2010-2011_CM",
        }
    )
    jobs = [("X", e, 547747, 4331825, 192, 960, cache) for e in list(years)[-10:]]
    get(cache, out / "extra.csv", jobs)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
