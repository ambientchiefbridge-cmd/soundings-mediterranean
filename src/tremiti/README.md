# Replay the Corvine and Tremiti investigation

[Report](../../docs/reports/tremiti-and-corvine.md) · [Data](../../data/tremiti) · [Source terms](../../NOTICE.md#puglia)

From the repository root, with requirements.txt installed, run any of the following in a clean environment. Use a fresh output path each time.

```sh
python -m src.tremiti.run
python -m src.tremiti.run --cache /path/to/raw-inputs --out /path/to/replay
python -m src.tremiti.run --download --out /path/to/fresh
```

The first command checks table relationships and recomputes both EMODnet tables offline from the bundled, compressed NetCDF subset. Full replay reads raw files named in sources.csv, national.csv and pianosa.csv, regenerates all 14 tables, compares parsed values, then renders the map. Cache mode needs no network and ignores cached CSVs. Download mode stops on source changes. Public catalogues change, and even a harmless re-encoding of a WMS frame can change a digest. Paper interpretation and manual image inspection require separate review. Replay does not establish an archaeological identification.

## Photo sampling

1. Project the public Puglia cave list to EPSG 32633. Keep points inside 520–649 km easting and 4,595–4,700 km northing within 200 m of a negative bathymetry cell centre. Group by the southwest corner of the containing kilometre square. A cave may have multiple entrances. The optional sea_words grouping uses a keyword in access descriptions and is vulnerable to both missed words and false matches. The independent Pianosa window is anchored to an island reported in a caving journal.
2. Blue-green pixels satisfy B > R + 12, G > R + 9 and R < 135. Require 289/361 like pixels in a 19 × 19 square on at least two dates. Make a second mask in the same way for the complementary class. Measure distances to the two masks for cave points and eight approximately 49.7 m shifts. The edge flag requires both distances at most 30 m.
3. On a 9-pixel lattice within the central kilometre test radii of 24 and 42 pixels. The centre must be within 130 m of the first mask and 30 m of the second. On the 2012 layer subtract central brightness from the lower quartile of eight equally spaced rim samples, each using a 13-pixel box mean. Reject a sample if a pixel in its central 5 × 5 has grey level outside 2–253. This also excludes some real highlights and deep shadows. Keep up to 150 positive contrasts per radius then the best five centres at least 70 pixels apart per square.
4. Freeze radius and pixel location. Compare the lesser of the two older contrasts to the same statistic at eight 71-pixel shifts. Usable shifts must meet the geometry and colour constraints with both older contrasts available. Require four usable offsets and a usable centre. A winner must be positive and strictly beat all usable offsets. Control values are rounded to hundredths. Registration errors are uncorrected. The three-date colour gate and spatial correlation mean that older images are not a fully independent validation set.
5. marks.csv gives nearest records within the coastal sample. nearby.csv uses the full coordinate list for all peaks and shifts. Distances are rounded to 0.1 m for tabulation only. For the exploratory colour comparison, subtract blue-green fraction at radius ±4 pixels from the fraction within half-radius. Require at least 80% of pixels in both regions to have every channel in 2–253. A hit needs a difference of at least 0.30. The report counts two or three hits. Invalid comparisons never contribute hits.

## Landscape model

Use the [EMODnet DTM 2024](https://doi.org/10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1) regional grid of 1,655,349 cells. The main model treats missing elevations as current land and exposes cells at or above each trial level. For each island use bisection on a 0.1 m grid to find the first continuous path of four-connected exposed cells to the Gargano seed inside this region. Check diagonals separately, then block missing cells and use nearest finite cells at least as high as −15 m. Threshold resolution is numerical only. No corrections were made for erosion, sedimentation, datum differences or crustal motion.

At a threshold, step_cells counts newly exposed cells in the merged component. Contact includes whole contiguous patches among these newly exposed cells that touch both previous components. These counts do not imply that every cell is necessary to connect them. In the interpolation flag field 0 means non-interpolated, 1 interpolated and 127 unspecified. The column called direct counts only flag 0. The ETOPO comparison uses rasterio to window the elevation and source rasters. Its contact test uses the same four-neighbour rule. Source ID 1 indicates the GEBCO input grid.

The map combines EU bathymetry under CC BY 4.0 and the project's calculated land masks. The Italian national orthophotos, catalogue contents, reports and ETOPO rasters are referenced only.
