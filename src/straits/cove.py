import sys
from pathlib import Path

from images import years
from pyproj import Transformer
from selectors_coast import get

print(
    Transformer.from_crs(4326, 7791, always_xy=True).transform(
        8 + 14 / 60 + 33.21 / 3600, 40 + 37 / 60 + 40.83 / 3600
    ),
    flush=True,
)


def run(folder, out):
    years.update(
        {
            "relief": "Mosaico_DTM_1m_ombre",
            "bt": "Mosaico_DBGT_10k_22_V05_RGB",
            "ct": "CTR_1994_2000_GB",
            "13": "ortofoto_2013",
            "10": "ortofoto_2010",
            "ikonos": "mosaico_Ikonos_2005",
        }
    )
    jobs = [
        ("cove", e, 431700, 4500560, 480, 2048 if e == "coast" else 1200)
        for e in [
            "relief",
            "coast",
            "54",
            "68",
            "97",
            "06",
            "10",
            "13",
            "16",
            "19",
            "25",
            "bt",
            "ikonos",
        ]
    ]
    jobs += [("summit", e, 435900, 4497800, 1800, 1440) for e in ["ct", "bt"]]
    get(folder, out / "cove.csv", [(*q, folder) for q in jobs])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
