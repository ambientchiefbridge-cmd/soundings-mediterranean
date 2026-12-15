# Methods and limits

**Question.** How often does a large dark, three-sided pattern in public 10 m imagery persist across years, and how often does it fall near a known coastal record compared with other eligible water positions in the same scene?

## What this adds to earlier work

Broad maritime inventories, automatic detection and satellite study of ancient harbours already exist. The distinctive output here is an auditable set of exact fits, negative results, older-scene tests, bearing controls and local comparison counts. A targeted literature and repository search found no identical published run. This is neither a priority claim nor a benchmark victory over previous methods.

| Work | What it already did | Consequence for this experiment |
| --- | --- | --- |
| [Ancient Ports](https://www.ancientportsantiques.com/docs-pdf/), [MarEA](https://link.springer.com/article/10.1007/s11457-022-09338-z) and [Cyrenaica Coastal Survey](https://link.springer.com/article/10.1007/s11457-022-09336-1) | Extensive inventory, remote assessment and field documentation | Start with published records. Keep their provenance separate. A point outside a gazetteer may already be inventoried locally. |
| [Tyre and Ras Ibn Hani](https://www.sciencedirect.com/science/article/pii/S2352409X2100242X) and [Asopos, 2026](https://www.mdpi.com/2077-1312/14/15/1356) | Tested satellite-derived depth against other measurements, including high-resolution and field data | With no local depth measurements here, use relative contrast only. No depth or palaeoshoreline inference. |
| [Aegina](https://www.mdpi.com/2072-4292/13/21/4462), [Baia](https://www.mdpi.com/2072-4292/16/11/1908) and [Caesarea](https://www.mdpi.com/2077-1312/13/5/940) | Acoustic mapping, automated or semi-automated extraction and site-specific corroboration | Size templates for large features and make the missing physical validation explicit. A 10 m scene cannot replace these surveys. |
| [Themistocleous et al. on Amathous](https://elib.dlr.de/209103/1/themistocleous2024.pdf) and [the Magydos diver survey](https://www.archaeopress.com/Archaeopress/download/9781784918514#page=95) | Earlier satellite work at the pilot site and mapped harbour structures at a separate site | Treat both as known comparisons. A template near either site cannot count as a discovery. |

## Coverage and input selection

The catalogue is a sampling frame. Window selection strongly favours coasts with prior records. This is not complete coverage of the Mediterranean. A shallow-looking pixel is not a measured depth.

* The rules in [windows.py](src/windows.py) select a geographic and catalogue-ID subset of surviving submerged remains and recorded breakwaters, plus named comparison entries. Of 569 records at 566 distinct coordinates, 445 have the source code rs, 95 have r and 29 have neither. Multiple parts of a port and alternate names can share a place. A sector is the country label of the first seed for a window.
* The 387 searched units are 1,024 × 1,024 pixel blocks of Sentinel-2 Level-2A cloud-optimized GeoTIFFs. Some UTM tiles overlap, and a window includes both land and water. Window counts cannot simply be multiplied to give a unique surveyed area.
* For each relevant tile, Earth Search supplied an August–October 2025 candidate list with matching transform, UTM projection and applied reflectance offset. Rank by tile cloud percentage plus 0.8 times nodata percentage plus a 0.7 penalty for August. Choose three dates at least 12 days apart. For five blocks with coverage problems, requery July–October for the same grid using the actual seed, rank by cloud with a one-point July/August penalty, and require over 95% nonzero green pixels. The final dates span 2 August to 31 October. Scene ordering is by selection, not chronology.
* On windows with priority matches, take one matching-grid scene each for August–October 2021 and 2019 using the original tile ranking. The earlier images were evaluated after the 2025 search with the template frozen. These are temporal checks. Pilot work at Amathus had used earlier imagery, and the years, coastline and sensor family are correlated.
* The separate L1 follow-up uses three June–October 2025 scenes selected by lowest cloud plus 0.8 times missing coverage, at least 14 days apart, and one each from 2021 and 2019. It is a visual test for a literature claim. It is excluded from the search, control and catalogue totals.
* [windows.json](data/windows.json) freezes each selected scene ID, URL, affine transform, cloud and missing-data metadata, block offsets, seed IDs and history. Pixel indices start at zero at the top left. The centre is at X + 10x + 5, Y − 10y − 5 m in EPSG 32600 + zone. Persisted latitude and longitude use WGS84. Exact inputs are preferable to re-querying a changing catalogue.

## Detection

[Read the detector](src/detect.py), [geometry](src/kernel.py) and [checks](src/checks.py).

1. Use blue, green and near-infrared digital numbers B02, B03, B08. A provisional water pixel requires 0 < NIR < 1,050, blue > NIR + 10 and green > NIR + 5. With fewer than 600 such pixels the scene has no valid water. Otherwise retain NIR below the provisional 30th percentile plus 175.
2. Form 0.65 × green + 0.35 × blue − NIR and subtract the water 25th percentile. Median the three images, require water votes on two dates, and drop four-connected water components smaller than 2,500 pixels. Smooth using a mask-normalized Gaussian with σ = 0.8 pixels. This is a visibility heuristic. Turbidity, glint, cloud, shadow, seagrass and beachrock can all matter.
3. Test even row and column positions 4–22 pixels from a mask edge, omitting the outer 25 pixels. The local orientation comes from the gradient of the blurred water mask. Test five offsets from −30° through +30° at 15° steps, widths of 120, 160, 200 and 240 m, and straight or flared arms. Height is 75% of nominal width. The 8,278,412 centres give 331,136,480 template placements.
4. At nine positions on each side compare the edge with both flanks at an offset of 23% of the width. Use nearest pixels, clip signed differences to ±180, require at least seven wet triplets per side and take the weaker mean flank contrast. All three sides must be positive. The score is half the mean of the three sides plus half the weakest side. Scores are contrast units.
5. Retain the best fit per centre, then suppress lower scores within 29 pixels per window above a floor of 8. This yields 5,763 peaks. Greedy global suppression at 300 m leaves 5,450. Require median score ≥20 and score ≥8 on each of three 2025 dates at that same geometry. Use scores stored to two decimals. This leaves 591 fits in 170 windows.
6. Apply the fixed test again in 2021 and 2019. A blank score can mean insufficient coverage or an edge with nonpositive contrast. In 2021, 124 fell short of seven valid triplets on at least one side. In 2019, 62 did. The earlier tests pass for 246 and 262 respectively, with 161 passing both in 78 windows.
7. For these 161, change only the angle in 15° increments. Of 23 alternatives, count those meeting the sampling rule in both historical scenes, then those that clear 8 on both. The 26 highlighted fits are ≥1 km from both datasets’ nearest representative points, with at least 12 usable alternatives and zero alternative passes. The cutoff is exploratory and was chosen after inspecting results. Nearby angles are correlated. A failed rotation cannot distinguish stone from vegetation.

## Comparison against nearby water

The proximity comparison uses all 4,861 geocoded Ancient Ports records in the open bounds (27°–48° N, 10° W–41° E), including places outside the 569 seed entries. The second cross-check uses 27,318 Pleiades representative points in the same box. The sources overlap. Distances are rounded Euclidean chord lengths on a sphere of radius 6,371 km. A representative point can miss the shoreline by kilometres. Rough positions are flagged in the atlas.

For each of 591 fits, sample up to 2,048 centres without replacement from the same window and two-pixel distance-to-water-edge bin. Keep width, flare and angle relative to the local mask gradient. Require the same sample coverage in the composite and all three discovery images. Contrast does not enter control selection. The random seed is the numerical M identifier. The candidate itself may be sampled. There are 425,635 eligible control draws in total. Some individual sets are sparse. Weight every fit equally by adding its fraction of nearby controls. Potential controls can recur across fits.

| Group | Radius | Observed | Expected | Observed minus expected, percentage points | 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| 591 discovery matches | 250 m | 40 | 19.36 | +3.49 | +1.52 to +5.76 |
| 591 discovery matches | 500 m | 85 | 62.61 | +3.79 | +1.19 to +6.60 |
| 161 five-date repeats | 250 m | 8 | 5.06 | +1.82 | −1.18 to +5.42 |
| 161 five-date repeats | 500 m | 21 | 16.53 | +2.77 | −2.02 to +8.28 |

Intervals are percentile estimates from 10,000 paired resamples of whole windows with replacement, seed 20190901. They omit uncertainty in the catalogue, contamination by modern facilities and dependence across neighbouring windows. The discovery group is enriched near listed places under this baseline. Both intervals for the five-date subset include zero. The strongest claim is about a spatial association in selected windows. Neither archaeological precision nor recall is known. The controls do not match geology, turbidity or development. Selection after examining images and hundreds of millions of trials increases false positives.

## File guide

* [peaks.csv](data/peaks.csv) records every retained peak, nominal width in pixels, angle in image coordinates, flare, UTM pixel location, per-date scores and nearest port record. IDs follow decreasing median score. They are not ranks of archaeological credibility.
* [matches.csv](data/matches.csv) adds historical scores, minimum valid triplet counts, Pleiades IDs, distance and precision, rotation counts, filters and comparison counts. The same 591 records are in [GeoJSON](data/matches.geojson). [shortlist.csv](data/shortlist.csv) is a subset. The R and M prefixes in the UI disambiguate identities. Port IDs are strings and can include decimal points.
* [rotations.json](data/rotations.json) contains the 2021 and 2019 scores for each five-date match. Index zero is the original bearing. A null is insufficient coverage and zero denotes no positive fit on all three sides.
* [references.csv](data/references.csv) contains abbreviated labels and facility hints from the catalogue. A question mark preserves a tentative flag. Some links reflect a catalogue association, while Pleiades links on M cards always refer to the nearest point.
* [maps.py](src/maps.py) creates lossless false-colour panels. Each strip starts with the 2025 median and continues in manifest order. Match strips append 2021 and 2019. Standard frames span 810 m. The separate literature view spans 1,610 m. Pixels beyond a block have no data. Map coastlines are simplified for overview use only. Dashed overlays are template vertices, never archaeological boundaries.
