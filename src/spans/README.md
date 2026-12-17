# Replaying the island crossing tests

[Field report](../../docs/reports/island-crossings.md) · [Photographs](../../figures/spans) · [Results](../../data/spans) · [Credits](../../NOTICE.md#island-crossings)

From the repository root, install the repository requirements. These offline commands check frozen results, verify the 16 bundled source files and regenerate the two plates.

~~~sh
python -m src.spans.run
python -m src.spans.plate ../span-plates
~~~

For a numerical replay use separate directories outside the repository. Downloading retrieves four large land-cover tiles, the two observation archives and unbundled DGU responses. Omit --download for a populated cache. The optional --field points to the three southern tiles and two archives. The optional --north locates n45.tif. Both default to the cache. Changed checksums stop the replay.

~~~sh
python -m src.spans.run --cache ../span-cache --out ../span-results --download
python -m src.spans.context ../span-cache ../span-results
python -m src.spans.habitats ../span-cache ../span-results
~~~

The first command compares channels, routes, scores, fixed, longer, repeat and observations against the release. The optional next two commands create fresh registry and sections tables using cached JSON or live WFS data. Compare those separately because the services change. habitat.csv records additional spot queries with URLs. Blank codes indicate no returned feature. Map readings, coverage checks and literature review are outside the replay.

## Which crossings?

[plan.py](plan.py) reprojects [three southern tiles](../../data/prehistory/water.csv) and [the northern tile](../../data/isola/water.csv) of ESA WorldCover 2021 to EPSG:3765. Each 40 km block has a 2 km buffer. Treat the largest connected class 80 patch as water in blocks with at least 150,000 such connected cells. This heuristic can include estuaries and miss narrow channels. Select islands by centroid in the inner block, 6–2,400 cells in area and at most 130 cells along either map dimension. Each grid cell is 10 m square.

The nearest larger component must have at least twice the area and at least 24 cells. Use OpenCV's approximate Euclidean distance transform with labels in a 58-cell margin. Accept gaps of 7–45 cells and require water at the middle 25 of 31 interpolated samples. The 375 retained [pairs](../../data/spans/channels.csv) include 113 where an 820 m square at the midpoint has at least 100 m rounded clearance from the earlier extents indexed in plan.old(). This tests separation from prior project searches. The larger, displaced source photos can overlap. Area and built counts are cells. X and Y mark the small island, dx and dy point to the target shore. Longitude and latitude refer to the midpoint.

The four extra [routes](../../data/spans/routes.csv) are exploratory references. Pasman follows the earlier Neviđane approach. Babuljas and Ricul were adjusted after viewing imagery. Galesnjak uses the land-cover route from Ričul towards the other islet. Their axes approximate geographic settings. No excavated wall coordinates were fitted.

## The 48 m search

[images.csv](../../data/spans/images.csv) contains 351 WMS requests. Each 860 m frame has 1,720 pixels per side and is offset 245 m across the route to reduce overlap with provider marks. Order is DOF_LIDAR_2022_2023 (colour aerial), 2014–16 and 2011. Requested spacing does not establish effective ground resolution. No depth values were used. [context.csv](../../data/spans/context.csv) records another 170 requests, including blank services, HOK5 and TK25 maps, and 660 m aerials at 2,200 pixels. Series names are product labels. Overlapping source flights can occur.

Reduce to 1 m by area averaging. Retain blue minus red > 11, green minus red > 4 and red < 145. Mask the central provider annotation and exclude pixels within four cells of green ≤ 4 or ≥ 247. Blur 80% green plus 20% blue with a 9 × 9 Gaussian at sigma 1.3 m. Remap to axes along the crossing and to its left. Colour rules can accept land or deep water and reject valid sand or dark vegetation. Visibility below means mask eligibility only.

At 17 stations 3 m apart test if the centre is more than two intensity units brighter than **both** flanks at ±5, ±9 or ±14 m. Also test darker centres, added after looking at the references. Try starts every 4 m leaving 8 m at either end. Each end can move ±24 m by 3 m with at most 12 m change in offset, giving 133 endpoint pairs. Repeat on axes shifted by −120, −60, +60 and +120 m. All five bands get the same search budget. Offset bands may cross land, a reef or a real archaeological site.

The score is the fifth smallest contrast, with missing values set to negative infinity. A pass needs 13 of 17. In [scores.csv](../../data/spans/scores.csv), first columns describe the newest frame, fixed_count retests its highest scoring placement without moving it, and joint fields search again using each station's minimum across the three frames. The final geometry, counts and score refer to the best joint fit. side0 and side1 already include the band displacement. Empty fields mean too few eligible stations.

| Set and sign | Bands | Placements | First eligible / passing | Joint eligible / passing | Bands with a joint pass |
|---|---:|---:|---:|---:|---:|
| Search bright | 113 | 1,979,838 | 1,716,350 / 920 | 1,316,228 / 47 | 2 |
| Shifted bright | 452 | 7,919,352 | 5,828,930 / 5,435 | 4,470,950 / 81 | 5 |
| Search dark | 113 | 1,979,838 | 1,716,350 / 239 | 1,316,228 / 0 | 0 |
| Shifted dark | 452 | 7,919,352 | 5,828,930 / 1,343 | 4,470,950 / 185 | 2 |
| Reference bright | 4 | 90,573 | 85,146 / 1,383 | 84,502 / 427 | 2 |
| Shifted reference bright | 16 | 362,292 | 271,713 / 228 | 268,216 / 14 | 1 |
| Reference dark | 4 | 90,573 | 85,146 / 250 | 84,502 / 63 | 2 |
| Shifted reference dark | 16 | 362,292 | 271,713 / 21 | 268,216 / 0 | 0 |

Of 113 axes, 106 had at least one eligible first placement, 96 a joint one. The comparable numbers were 424 and 378 of 452 shifted bands. Of 21 central bright first passes, 16 best placements remained eligible and two passed at the same stations. Shifted bright counts were 51, 44 and two. Central dark counts were 11, seven and zero. Shifted dark counts were 33, 27 and two.

[fixed.csv](../../data/spans/fixed.csv) retests all nine passing search band/sign combinations, one near miss J048 and five reference combinations without changing positions. Include each nonuniform additional aerial with ≥13 eligible stations. Take the minimum across products and compare with parallel translations every 4 m, 32–120 m to either side where both flanks fit. The same product list applies to those translations. In an exploratory sensitivity test only the extra products replace the colour requirements with red < 210 while retaining the annotation and boundary masks. Under the original rule 275 of 377 search translations and 141 of 226 reference translations were usable. The relaxed rule gave 309 and 141. None passed. Eligible comparisons vary by location and can be zero, as at J070 under the original rule.

## The 96 m follow-up

After inspecting Stipanac we allowed either sign in each product and weak contrast in one product. Use 33 stations 3 m apart, starts every 8 m, the same end margins, endpoint pairs, widths and shifted axes. Each of eight sign assignments is constant within each photo. A station needs contrast >1.5 on both sides in at least two products. A placement passes at ≥25 stations for any assignment. Count each geometry once. Ties use the first assignment, so BBB can include a frame with no bright stations. [longer.csv](../../data/spans/longer.csv) records the best count and all denominators.

| Set | Bands with enough length | With eligible placements | Placements | Eligible | Passing | Bands passing |
|---|---:|---:|---:|---:|---:|---:|
| Search | 96 / 113 | 96 | 742,539 | 715,819 | 8 | 1 |
| Shifted | 384 / 452 | 358 | 2,970,156 | 2,232,139 | 561 | 8 |
| References | 4 / 4 | 4 | 35,910 | 34,242 | 346 | 2 |
| Shifted references | 16 / 16 | 16 | 143,640 | 109,016 | 0 | 0 |

[repeat.csv](../../data/spans/repeat.csv) fixes the best geometry in each of the 11 passing bands. B and D give the larger bright or dark count per product. A blank has fewer than 25 eligible stations or no usable image. Require ≥25 supporting stations in each of ≥3 additional products. Two of nine search bands and both reference bands passed. Of 333 search translations, 294 had ≥3 eligible products and zero passed. Corresponding reference counts were 92, 77 and zero. These nearby lines overlap and the imagery may be shared. This is a test of spatial persistence after selection. It yields no calibrated probability of human construction or age.

## External checks

[observations.csv](../../data/spans/observations.csv) uses the [two national occurrence archives](../../data/prehistory/observations.csv), 1,588 drop-camera and nine diving or ROV records. Distances are from the nearest reported point to the route, selected 48 m test chord or Vela Nozdra centre. Locations can repeat and track shapes are unknown. [registry.csv](../../data/spans/registry.csv) checks the same 133 geometries against 1,142 public archaeological polygons. The [habitat sections](../../data/spans/sections.csv) intersect four selected straight chords and four translations each with the mapped polygons. They use along-axis offsets, not rounded raster stations. Map boundary precision is much lower than the displayed arithmetic precision. See the [source terms](../../NOTICE.md#island-crossings).
