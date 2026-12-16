# Reproduce the mainland survey

Run from the repository root in a clean Python environment. The reference run used Python 3.14, numpy 2.5.2, opencv-python-headless 5.1.0.95, scipy 1.18.1, pyproj 3.8.0, shapely 2.2.0 and requests. OpenCV line fits and floating point results may vary with the build. No GIS account is needed.

```sh
python src/banks/verify.py
python src/banks/replay.py scratch/raw --download
python src/banks/search.py scratch/raw scratch/out
python src/banks/retest.py scratch/raw scratch/out
python src/banks/almanarre.py scratch/raw scratch/out
python src/banks/cover.py scratch/raw scratch/out scratch/ofb
python src/banks/verify.py scratch/out
python src/banks/view.py scratch/raw scratch/photos scratch/views
```

The first check is offline. Full replay fetches 456 ranges totalling about 764 MB from 37 archives, expands 532 members to 3.50 GB and checks lengths, CRC32 and SHA-256. Omit --download to rebuild from cached blocks. Fresh runs also fetch the listed OFB map responses and selected IGN photos. These live services can change. The OFB overlays and photos are not inputs to the terrain detector. Compare CSV outputs before replacing published files. The original 14 generated analysis tables were reproduced byte for byte from a separate directory of cached blocks with the same OFB responses.

The 451 MNT files include areas overlapping previous search windows. search.py uses the previous atlas coverage and the Corsica grid list to filter them. It writes .banks caches beside source files. Use a fresh directory when changing the detector. Point retests use the 67 Languedoc 2011 clouds and two southern Giens clouds. The archive list also includes seven acquisition metadata files, a western Giens cloud used for sections and four nearby comparison clouds. The date string in an axis ID is from the member name. It can differ from acquisition by years.

Coordinates are Lambert-93 metres (EPSG:2154), angles counterclockwise from east, heights IGN69. For retests, left and right columns denote the negative and positive normal offsets respectively. Each file in the viewer stores signed little-endian 16-bit centimetres, west to east, top row first, with every other column retained and 32767 for missing data. In photos.csv gray_sd is a simple uniform-image check. None of the 1980–95 requests yielded usable contrast. The viewer includes no blank frames.

To inspect the published viewer locally, run `python -m http.server 8000 --bind 127.0.0.1 --directory docs` and open [banks.html](http://127.0.0.1:8000/banks.html). See [field report](../../BANKS.md) and [credits](../../NOTICE.md).
