# Reproduce the two location tests

[Report](../../TRAIL.md) · [Data](../../data/trail) · [Source credits](../../NOTICE.md)

Run from the repository root with the pinned [requirements](../../requirements.txt) and Pillow for the figure. The reference run used Python 3.14 on Windows and one OpenCV thread. Keep assertions enabled. The plot uses Arial or DejaVu Sans.

~~~sh
python src/trail/run.py
python src/trail/run.py --download --cache scratch/trail --out scratch/first
python src/trail/run.py --cache scratch/trail --out scratch/second
python src/trail/run.py --out scratch/second
python src/trail/plate.py data/trail scratch/locations.png
~~~

The first command checks the published results offline. The second downloads missing files, verifies SHA-256 and recomputes 15 tables. The third reuses the cache offline. The fourth compares a separate output with the published tables. The last command redraws the chart. Pass --cape with an existing Cape ground directory and --tile with an existing WorldCover N39E006.tif to reuse them. Use a separate output directory. The reference replay used cached files. Provider changes, library versions and floating point differences can interrupt replay.

## Inputs and manual observations

* [Images](../../data/trail/images.csv), [wide views](../../data/trail/wide.csv), [historical views](../../data/trail/history.csv), [inlet](../../data/trail/inset.csv) and [offset](../../data/trail/offset.csv) total 239 regional WMS responses, including context maps and requests with incomplete coverage. Filenames in cache/img are id-layer.jpg. Pixel size is the requested spacing. It can be much finer than the original imagery. Layer names supply date ranges. Separate layers may reuse flights. The nonwhite fraction cannot establish water clarity.
* [Regional context](../../data/trail/sources.csv) and [infrastructure](../../data/trail/works.csv) identify the vector queries. Save each layer as cache/vec/layer.json. Hashes cover the ordered features array serialized with sorted keys, ASCII escapes and compact separators. The inventories are context, with incomplete coverage. The scanner does not use them to select anomalies.
* For the coast use the 19 Ferrato DTM rows in the [2008 coastal lidar manifest](../../data/cape/lidar.csv) and the Ferrato marine coastline in [Cape sources](../../data/cape/sources.csv). The [WorldCover manifest](../../data/tides/sources.csv) supplies N39E006.tif. The [Copernicus GLO-30 surface model](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N39_00_E009_00_DEM/Copernicus_DSM_COG_10_N39_00_E009_00_DEM.tif) is cached as cat/dem. See [run.py](run.py) for hash checks.
* The [journal PDF](https://www.fastionline.org/files/original/ddc27018134118651e6a75e98a38cb58eec87884.pdf#page=26) is verified locally as santadi.pdf. The [journal record](https://www.fastionline.org/s/folder/item/97207) identifies the source. Coordinates in [sketch.py](sketch.py) are manual readings of figures 29 and 30 at 144 dpi, page origin at top left. The 1954 reference uses the wide image cropped from column 510, row 550. Anchor assumptions are the head of the inlet, the point farther north, the two sides of the mouth and the former barracks. Only the inlet and mouth points are shared with figure 30.
* [Video log](../../data/trail/videos.csv) records public links, uploader, date and sampling metadata. Zero interval means the preview format reported no fixed step. The inspection used sampled thumbnail grids and selected public stills. [sky.py](sky.py) contains manual column and row observations on the 480 × 360 [surface still](https://i.ytimg.com/vi/8WzOVsoU0BY/hq1.jpg) including its margins. The videos and stills are outside the automated replay. A repeat must check that the same preview is displayed. The program reproduces calculations from the manual readings. It cannot verify the readings or the source attribution independently.

## Terrain and camera geometry

All horizontal coordinates use EPSG:7791 in metres. [sky.py](sky.py) computes the maximum elevation slope every half degree from a 0.25 m eye height. Nearby bare terrain at least 1.7 m high is sampled every 2 m from 25 to 1,700 m. The surface model extends the rays from 1.3 to 40 km in 30 m steps with an Earth curvature correction. The rasters have limited extents. No refraction, wave model or correction for local trees is applied. The coastal lidar describes exposed terrain.

[skyline.csv](../../data/trail/skyline.csv) and [curves.csv](../../data/trail/curves.csv) test seven illustrative fixed locations. [rocks.py](rocks.py) samples 16 positions on each of two buffers at 5 and 13 m around eight mapped outcrops and one small, manually marked rock. It excludes points on these polygons or at terrain elevations of at least 1.2 m. Names in the tables are descriptive labels. Proximity to C34 and C35 uses the nearest of the three previously measured [centres](../../data/cape/members.csv) in each group.

For each view the code tests widths of 60° through 130° in 2° steps, half-degree headings and either a rectilinear projection or an approximate equidistant horizontal projection. It estimates a linear tilt and central level with clipping. The base range is rows 187–191 and slopes −0.035 to −0.020 px/px. The wide range allows rows 185–195 and slopes −0.046 to −0.012. Compare [viewpoints.csv](../../data/trail/viewpoints.csv) with [span.csv](../../data/trail/span.csv) to see the first optimum and where the mapped edges would fall. The nearest point on the outcrop must project into columns 80–310. [joint.csv](../../data/trail/joint.csv) refits with the added constraint that projected edges lie within 30 px of columns 75 and 310. Empty cells indicate no admissible fit. The width of a waterline polygon only approximates a visible rock silhouette. Only one frame was used, and the camera search favours locations with more admissible poses.

## Lagoon tests

[plan.py](plan.py) selects non-overlapping 400 m squares around a connected WorldCover water component. Tests in [run.py](run.py) check the earlier three Sardinian releases. The screen uses a 40 m image margin, excludes the central lettering and approximates a 20–220 m distance from the water boundary. It can include shoreline structures, emergent material and vegetation. Some squares contain no retained peaks.

[scan.py](scan.py) resamples the green channel to 1 m and smooths it. Bright and dark discs and rims are tested at radii 5, 7, 9, 12, 16 and 20 m. The score weights the weaker response across 2006–08 and 2025 by the squared fraction of 32 directions passing on both dates. A rim must beat the inside and outside samples by more than one grey level. For a patch both inner samples must beat the outside. Filters retain local peaks, require at least eight shared directions and cap the count per shape. Fixed-position checks use 2016 and 2019, with 1954–55 for context. The restricted pass was added after inspecting false positives. It excludes windows whose 19 m neighbourhood reaches 121 in the earlier or 158 in the later search layer. The passes overlap.

[tip.py](tip.py) compares median green within 4 m to the band at 7–12 m and 48 shifted centres at offsets of 22 and 35 m. These controls are unmasked. The initial scan uses only in-mask shifts, giving 38 at this point. Neither estimates a false discovery rate.

[sketch.py](sketch.py) fits translation, rotation and uniform scale to each of four sets of landmark readings. Each fit is repeated omitting one landmark at a time. Two landmarks can always give an exact training fit. The omitted residual is then especially important. [inner.py](inner.py) checks three small peaks on three dates using a difference of Gaussians within 15 request pixels of the 2006–08 readings. Apparent precision in the tables is computational.

A local search uses the union of 105 m circles around the four full reconstructions. This distance is a sensitivity choice near the largest landmark RMS error. It has no coverage guarantee. Margins exclude lettering and the row of points. A second request covers more centres without counting the same centre twice. The search uses 1997, 2006–08 and 2013 with comparison layers 2010, 2016 and 2025. The final directional test is centred on the three points themselves. These analyses are exploratory, with dates reused across experiments. Poor visibility or a failure to pass the filters cannot exclude buried remains.
