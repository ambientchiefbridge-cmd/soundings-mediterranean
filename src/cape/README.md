# Reproduce the Capo Ferrato search

[Field report](../../CAPE.md) · [Inputs and measurements](../../data/cape) · [Source terms](../../NOTICE.md)

Use the repository root and the pinned [requirements](../../requirements.txt) plus Pillow. The reference run used Windows, Python 3.14, Pillow 12.2 and one OpenCV thread. Keep assertions enabled. The plate uses Arial or DejaVu Sans.

~~~sh
python src/cape/run.py
python src/cape/run.py --download --cache scratch/cape --out scratch/first
python src/cape/run.py --cache scratch/cape --out scratch/replay
python src/cape/run.py --out scratch/replay
python src/cape/plate.py data/cape scratch/figu.png
~~~

The first command checks the published data offline. The second obtains the referenced files, checks hashes and rebuilds 16 tables. The third uses the same inputs offline in another directory. The fourth checks a previous output against the release. The final command redraws the plate. To reuse WorldCover, pass --tile followed by the path to N39E009.tif. Use a separate output folder. Map services can change their products. A different hash interrupts replay. The tables can also be sensitive to changes in floating point libraries and image decoding.

## Inputs

The replay verifies 438 JPEG responses, 10 regional vector responses, 23 compressed height grids and one WorldCover tile. The coastal frames and the on-land controls use Sardegna's public map services. WFS hashes cover the ordered features in compact, key-sorted JSON excluding response timestamps. Other hashes cover original bytes. Source links and request metadata are provided in the manifests below. The downloader replays those exact URLs. The collection scripts document the original selection.

| Manifest | Contents |
| --- | --- |
| [images](../../data/cape/images.csv), [reserve](../../data/cape/reserve.csv) | 42 C frames at five dates plus two regional map sheets |
| [lagoon](../../data/cape/lagoon.csv) | 13 L frames at five dates |
| [earlier](../../data/cape/earlier.csv) | 12 selected windows in 1954–55, 1997, IKONOS 2005 and 2013 for context |
| [micro](../../data/cape/micro.csv), [set](../../data/cape/set.csv) | Four individual sites and one C34 group, 15 products each |
| [parker](../../data/cape/parker.csv), [towers](../../data/cape/towers.csv) | Catalogue point and three land controls |
| [sources](../../data/cape/sources.csv), [southern](../../data/cape/southern.csv), [lidar](../../data/cape/lidar.csv) | Regional layers, coverage indexes, land terrain and surface grids |
| [WorldCover](../../data/tides/sources.csv) | ESA 2021 v200 N39E009 |

The previous [Tides](../../data/tides/frames.csv) and [Straits](../../data/straits/frames.csv) frames check local overlap. The [prior cross-sections](../../data/straits/crossings.csv) and [bearing functions](../straits/bearings.py) supply the earlier tower experiment. Source layers, inventories, geology and comparison views include contextual material beyond the numerical tests.

Layer 06 denotes 2006–08, coast is the 2022 coastal series, 22 is the general 2022 mosaic and ikonos is 2005. Other labels abbreviate the first year. The nonwhite field is the fraction of pixels with at least one channel below 248, not a measure of water visibility. C21 coast, Palmavera coast and Parker coast are blank by this measure. Other images have partial coverage, service lettering, glint, surf and compression. The requested pixel spacing can oversample the source, especially in older images. No depth conversion is attempted.

## Numerical workflow

1. [strip.py](strip.py) and [lagoon.py](lagoon.py) select squares along the connected WorldCover water class using an approximate distance transform. C requires 65 ten-metre cells within about 360 m of the boundary. L requires 120 within about 220 m. Each 400 m core has a 40 m image border. The selection windows, cape cut and extension are exploratory. [reserve.py](reserve.py), [towers.py](towers.py), [registry.py](registry.py), [south.py](south.py) and [collect.py](collect.py) describe the other original jobs.
2. [rings.py](rings.py) resamples to 0.5 m. A permissive colour test in at least two search products, eroded by about 5.5 m, excludes some land. It misses water too. The image centre is masked for service lettering. The search uses 19,046,026 possible coastal centres. At each it compares green intensity at ten radii from 2.5 to 8 m, in both polarities, with the average at radii 1.5 m smaller and larger. It takes the second largest of three responses. For each sign and radius it checks up to 35 local peaks above 1.2 levels. A direction supports the template if the rim beats both flanks after applying the sign. At least 10 of 36 directions must agree in two or more images. Ranking multiplies the squared fraction by the filter response capped at 12. Neighbour suppression keeps centres at least 6 m apart. The single-circle list retains ten per coastal square and 22 at Palmavera.
3. [confirm.py](confirm.py) retests frozen centres, signs and radii. Both counts directions that pass in both comparisons. The comparison positions use 24 bearings at distances of 18, 24 and 30 m with masking. Seventeen coastal detections have no eligible translations. Palmavera uses 2025, 2019 and 2006–08 in the search and 2016 and 2013 in the comparison. There is no water mask at Palmavera.
4. [groups.py](groups.py) returns to the original peaks. It keeps up to 65 separated centres with radius at least 3 m, 17 shared directions and a sum of best and worst single-date counts of at least 25. Each trio has one polarity and pairwise distances between 95% of summed radii and 30 m. Rank by weakest grade, then total. The winner per frame can translate up to 1.5 m as a unit independently in each comparison image. The score is the lowest of six counts. Eligible copies at 25, 35 and 45 m get identical freedom. The small comparison sets, selection and shared pixels preclude interpreting ranks as p-values. Member columns and rows are zero-based at 0.5 m, east and south positive from the upper left. X and Y in the other tables are metres in EPSG 7791.
5. [ground.py](ground.py) joins duplicate coast lines geometrically. The distance to the nearest segment includes islands. A separate metric uses only segments named CALA SA FIGU. The reference area for the catalogue point assumes a modern geographic grid and rounds both coordinates to the nearest minute, then uses an enclosing projected rectangle. This tests one assumption. Deliberately approximate or truncated coordinates need not follow it. Distances to prehistoric records cover only labelled entries within the regional query. Grid readings use the first valid terrain cell at the rounded position. Ground and surface elevation over the water cannot show the seabed. The lidar check of the towers subtracts the mean in an annulus of 1.2–1.65 times a chosen radius from a central disk within 0.65 times that radius. It maximises this difference separately within 8 m of each rounded mark. The crest gaps use 31 overlapping sections for each date. These are sensitivity cases, not estimates of position error.
6. [network.py](network.py) and [reach.py](reach.py) resample 56 m patches to a 0.2 m grid with 0.3 m smoothing and 72 directions. They follow the eight-connected component covering most of a thin rim at the 25th, 50th and 75th percentiles of sign-adjusted brightness there. Extends means it reaches three radii. Fills means it reaches inside 0.4 radii. The reference uses Palmavera's selected trio. The 40–60 m band is a later comparison to the literature, separate from the ranking.
7. [register.py](register.py) independently matches two landmark patches to 2006–08 by normalised correlation over ±8 m. It uses the mean shift if both correlations reach 0.65, the offsets differ by at most 1.5 m and neither hits a search edge. It does not fit rotation, perspective, refraction or water level. These thresholds, templates and visual interpretations are analyst choices.

The counts refer to measurements of contrast. A dark or light annulus by itself has no archaeological attribution. Coordinates are image samples, not verified site positions. The reference control tests whether the detector responds to known stone structures on land. It does not supply a calibrated false discovery rate in shallow water.
