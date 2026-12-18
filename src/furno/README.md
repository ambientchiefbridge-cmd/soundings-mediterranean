# Puglia shelf and cave checks

[Results](../../docs/reports/ice-age-puglia.md) · [Frozen tables and survey subsets](../../data/furno) · [Credits](../../NOTICE.md#puglia)

From the repository root with the dependencies in requirements.txt, run `python -m src.furno.run`. This checks table consistency and the hashes of four bundled datasets. To regenerate the map offline use

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copyfile
from src.furno import charts, run
with TemporaryDirectory() as tmp:
    folder = Path(tmp)
    run.unpack(folder)
    copyfile(run.data / 'levels.csv', folder / 'levels.csv')
    charts.plot(folder, Path("output"))
```

Full recomputation uses a separate output directory. Either supply the original response cache or request public files again.

```sh
python -m src.furno.run --cache /path/to/originals --out /path/to/new-directory
python -m src.furno.run --download --out /path/to/another-new-directory
```

The cache uses the relative paths in the file column, including img/. The four bundled files take priority. Public servers may require an interactive download, restrict availability or change their bytes. Map responses, query IDs and live catalogues can change. The replay reports a mismatch instead of treating new data as the release. A cache replay matched all 25 tables. That checks the calculation only.

## How to read the data

* **Coordinates.** UTM zone 33N, EPSG 32633. Requested origins are lower left corners. Pixel size follows the request and can be finer than the source. Raster rows count from the top.
* **Inputs.** sources.csv covers the public GIS layer, federation register, papers, municipal survey, EMODnet and rendered relief. The other ten request manifests cover 432 regional exports. overview drives the grid. The three year tables cover 104 cells each. focus covers Testa and Uluzzo, cluster the ten reference areas, cliff the validation set and castro the later coordinate check. reference and head document Scalo imagery examined for context. Only 2006 from reference drives the figure fit. Repeat exports in overlapping frames are not independent observations.
* **Shelf.** For each of three NetCDF subsets, retain four-connected cells as deep as or deeper than the trial level and connected to at least one cell 200 m deep. Distances are to centres. Test the subset edge against the nearest result. In levels.csv, flag 0 means the source marks the cell as uninterpolated, 1 as interpolated, 127 as missing information. The near fields cover connected cells within 500 m beyond the first distance. Each sector includes parts of the open sea. No ice or sediment model is fitted.
* **Catalogue.** The web list and map service differ in coverage. Read them separately. The keyword search uses the six fields in records.py. It is case insensitive and matches substrings including family and place names. Field text can be truncated. There is no inference from a missing word. The photo study uses the web list, keeps unique numbered point and name combinations, and assigns each non-reference position within 600 m to its nearest reference.
* **Cave test.** Label water-like pixels where blue exceeds red by more than 12, green exceeds red by more than 9, and red is below 135. In neighbors and validation, median is the median of three rounded percentages in a 6 m radius. The original criterion was at least 80%. The revised criterion requires both a water-like and a complementary patch within 30 m. Each patch must have at least 500 of 625 pixels of the specified class in at least two years. The two patch centres can differ. A missing distance fails. A cliff shadow can mimic water. Shift 0 is the source and 1–8 are comparison points every 45 degrees on a 50 m ring.
* **Examples.** Onorato et al. catalogue entries D10–D15, E1, E3 and E4 supplied the nine development cases. The separate sample was C4–C20 and D1–D9 plus D16, limited to numbered submerged or semi-submerged entries. Of 24 requested numbers, PU 110, 919, 940, 1541 and 116 lacked usable coordinates. Where there were two entrances take the first by rounded easting then northing. The additional set is regional and not a blind archaeological validation.
* **Rotondella.** Test the decimal strings as DD.MMSSsss. Keep only legal minutes and seconds. The alternate table uses distance to finite grid cells at elevation at least −50 m across all three subsets. The flag requires a shift from over 5 km to within 200 m of this grid. The test is exploratory and cannot replace survey data.
* **Grid and sweeps.** plan.py uses the 2019 overview colour mask to retain mixed squares. This can include inland water. sweeps lists finite centre, orientation and width combinations. The centre and both flanks must have complete masks at all five sections. For each section use the smaller green difference between a flank and the centre, then average. The 12 bearings run clockwise from grid north. Spacing is about 15 m for photos, 80 m for relief. Use up to 500 positive scores per bearing before suppressing neighbours closer than three flank spacings. Retain up to three photo or eight terrain peaks per request.
* **Comparisons.** tests lists in-bounds positions, with missing values for masked samples. Shifts are two flank spacings. The optical test uses the lesser of the two later-tested scores at fixed geometry. A positive minimum must beat all usable shifts with at least four available. Terrain reuses the original score. No distributional inference is made. overlap tests photo winners on the rendered map at 16 m and 28 m flank spacings. A missing row means the template centre is outside the sampled tile interiors. Blank scores indicate invalid support.
* **Sonar.** Compare the municipal contour vertices with the green channel of the national rendering. Median tones change from 247 near −1 m to 230 near −12 m. This supports using the order of the colours locally. No channel value is converted to metres. Label 6 in locator is a manually read numeral in a printed map. The image match holds out the part with source x at least 1,000 pixels. The residuals are image alignment errors only.
