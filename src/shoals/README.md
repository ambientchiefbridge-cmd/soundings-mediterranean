# Central Dalmatia · replay and methods

[Report](../../docs/reports/central-dalmatia.md) · [Input and output tables](../../data/shoals) · [Figures](../../figures/shoals) · [Credits](../../NOTICE.md#central-dalmatia)

Run these commands from the repository root after installing [requirements.txt](../../requirements.txt). The first checks frozen summaries, links between tables and the ten bundled JPEGs. The second draws the plates using only the repository. A local Arial or DejaVu Sans font is preferable. Fonts can change rendering.

```sh
python -m src.shoals.run
python -m src.shoals.plate ../plates
```

The complete run below checks 230 image and map hashes, WorldCover and the two occurrence members, runs both searches and compares 18 generated tables with the release. Use separate scratch and output paths. Omit --download for an existing cache. An optional --field directory holds wc15.tif and the two Bioportal ZIPs if separate from the imagery cache. The comparison reads CSV fields so CRLF and LF are equivalent.

```sh
python -m src.shoals.run --download --cache ../shoals-cache --out ../shoals-output
```

A WMS can change the JPEG encoding, layer coverage or provider mark. An upstream digest change stops reproduction. Keep the old cache and compare sources before rerunning on replacements. The exact coordinate operations available depend on PROJ. Archive hashes refer to occurrence.txt inside each ZIP. The replay does not re-query live habitat classifications, re-interpret papers, validate archaeological conclusions or measure bathymetry.

## Inputs

Each image manifest gives the exact request and SHA-256 digest. The cache uses img/ID-series.jpg. All projected positions use HTRS96 / Croatia TM (EPSG:3765) in metres unless stated. Image row zero is north. Angles increase clockwise from grid east. A request at 0.25 or 0.60 m per pixel sets the output grid. The usable source resolution varies. Product years can denote mosaics. DOF LiDAR is a colour orthophoto, with no height values. Multiple products may share observations.

| Input | Role |
|---|---|
| [Main](../../data/shoals/images.csv) and [alternate](../../data/shoals/alternate.csv) | 100 plus 62 DGU frames, 1,440 m wide and 2,400 pixels |
| [Soline](../../data/shoals/soline.csv) and [follow-ups](../../data/shoals/older.csv) | Seven calibration frames and three additional products per retained lead |
| [Detail](../../data/shoals/spot.csv), [Garbine](../../data/shoals/garbine.csv), [other arcs](../../data/shoals/comparisons.csv), [other shores](../../data/shoals/shores.csv) | 34 close views. B is Mala Rina, O is Vela Nozdra, G is Garbine. A and S identify comparison squares |
| [Maps](../../data/shoals/topo.csv) and [additional maps](../../data/shoals/charts.csv) | Six reference requests, TK25 and HOK5, used for place names |
| [WorldCover](../../data/prehistory/water.csv) and [field observations](../../data/prehistory/observations.csv) | N42E015 tile and two biological archives. The nearest camera and dive records use projected Euclidean distance |
| [Habitat points](../../data/shoals/habitat.csv) | 22 saved WFS queries and responses by field. First twelve ranked centres, four samples along B and six at or around O |
| [2011 gazette, p. 17](https://www.sibensko-kninska-zupanija.hr/upload/svskz/313/08.pdf#page=17) and [2021 gazette, p. 30](https://www.sibensko-kninska-zupanija.hr/upload/svskz/542/05.pdf#page=30) | Four vertices per plan transcribed in detail.py. The historical zone 5 grid is inferred from the magnitudes and location. EPSG:3907 to 3765, excluding ballpark transforms. The five operations are sensitivity checks, with no claim that each is locally preferred |

## Sampling

1. [plan.py](plan.py) considers 2,204 candidate squares, takes the largest connected WorldCover water component and requires at least 800 sea cells approximately 30–140 m from shore, 90 edge cells, 3,800 sea cells and at most 950 built cells. Compare the padded footprint to the initial atlas, Iunca, archive, crossings and prehistory windows. Require at least 100 m of rounded separation. Rank the 179 remaining candidates by nearshore cells plus twice the edge count minus 1.4 times the built count. Keep up to twelve centres per broad sector at least 2,250 m apart within the sector. Sector names label broad bounding regions.
2. The 50 disjoint 1,200 m cores have 120 m context on each side. For 2023 and 2021 requests with under 78% nonwhite pixels, try 2024 and 2022 respectively. Select the product with greater coverage in each pair. 37 cores use 2023 and 2021, thirteen use 2024 and 2022. Some still have substantial gaps. Nonwhite includes land. There is no mosaicking across gaps.
3. [neck.py](neck.py) reduces to 1 m cells and masks by WorldCover water, blue-green colour and a central provider-label exclusion. The signal is 80% green and 20% blue, smoothed with a 2 m Gaussian. Local brightening can still come from waves, shallow rock, labels or depth changes. The water distance is a raster estimate from modern land cover. It cannot locate an ancient shoreline.

## Two screens

**Pale edges.** Search centres every 2 m, testing radii 24, 32, 40, 48 and 56 m. Limit candidates to 1.13–2.65 radii from mapped land. A box-filter difference selects local dark centres. Keep a ray if the mean near the nominal radius exceeds both the inner and outer means by more than two intensity levels. At least seven of 32 must pass. For 1,244 surviving placements, try 32 directions, requiring a projected tip within 8 m of mapped land and at least three of seven cross-sections brighter than both flanks. These sections span 1.04–1.62 radii. Of 39,808 bearings, 756 passed. Rank by contrast and support, suppress overlaps and retain at most ten per window. The initial score differs from the repeat score.

[pairs.py](pairs.py) holds the centre, radius and heading fixed in the check product. Multiply the number of identical rays passing in both by the number of identical passing sections. The Soline calibration has 15 × 5 = 75. For each of seven detections with at least ten shared rays and five sections, [history.csv](../../data/shoals/history.csv) adds 2014–16, DOF LiDAR and 2011 in that order. Cumulative fields give the intersection so far. A flat-signal run counts usable sections. An unmasked run diagnoses exclusions, with no substitution into the main test. Soline's rank in each free search allows a 25 m centre tolerance. Its shifted baseline uses 2023 and 2021 only.

**Dark arcs.** [arcs.py](arcs.py) was designed after inspecting Vela Nozdra. It looks for a dark 5–8 m band between a lighter core and surround, within 12–150 m of mapped land. Local maxima over 15 × 15 cells must clear two intensity levels. Retain at least 16 of 32 dark rays in the search product. Count those same rays in the check product. The 22-ray comparison cut is the observed maximum, chosen after the search.

**Controls.** [baseline.py](baseline.py) translates each detection in 32 directions at two, three and four radii, or 30, 45 and 60 m for small arcs. Hold geometry fixed. Require a centre usable in both images, a shore distance within 15 m of the target and the original distance range. A collar requires seven jointly usable rays, three usable sections and the landward tip. Arcs require sixteen usable rays. 24 collar detections and one arc lack eligible local controls. Blank medians mean no comparison. The additional [wide test](../../data/shoals/wide_shifted.csv) evaluates the entire 2 m grid outside two radii in each finalist's square. The last columns locate its best control. Controls may overlap each other or other detected patterns. They do not undergo the peak optimization used on the targets. Their maxima show how easily a shape can recur, without estimating a false-positive rate.

## Exploratory measurements

[detail.py](detail.py) uses smoothed green values from the close views. The B and O origins lie 125 m east and south of each frame’s northwest corner. These positions and the three G traces were chosen visually. They are qualitative leads, unvalidated.

* At B the manual 117° line is sampled every 2 m. Average the axis and ±1 m offsets, then subtract that from the dimmer of the flank means at 11 and 13 m on each side. Compare the median over 12–30 m against 31 rotations. Rotations can cross land or other patches. This is a direction check only.
* At O the outer edge is the first bright crossing outwards from a minimum at 5–8 m. The three thresholds interpolate 40%, 50% and 60% between local intensity percentiles 15 and 80. Fit a circle by robust least squares excluding bearings 40–140° where an opening and boats are visible. Apply the same exclusion to three comparisons. The brightest direction uses a moving 21° mean through a 5–8.25 m band about the fitted centre. Boat pixels can influence it. The boundary analysis uses median centre offsets and median radius at the 50% threshold. Clearance is the centre-to-polygon distance minus that radius. A negative value means overlap with the projected full circle. It need not mean overlap with dark pixels.
* At G, 20 stations per fixed trace compare a central three-sample mean to flanks at 4 and 5 m. A two-level threshold is used throughout. These optical samples cannot discriminate fractured bedrock, seagrass or built fabric by themselves.
