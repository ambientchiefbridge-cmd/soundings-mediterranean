# Two dark bands off Punta Molentis

**The strongest paired pattern in this survey has a close geological parallel.** It recurs off southeastern Sardinia in seven aerial series spanning 1968 to 2025. A mapped body of granite porphyry 162 m away runs in nearly the same direction. No observation ties the submerged bands to construction or a date. A separate analysis of [dated oak piles at Lake Ohrid](#oak-piles-at-lake-ohrid) tests a question about a known Bronze Age settlement.

[1968 aerial](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3Aortofoto_1968&styles=&srs=EPSG%3A7791&bbox=547651%2C4331729%2C547843%2C4331921&format=image%2Fjpeg&width=960&height=960) · [1997 aerial](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3Aortofoto_1997_costa&styles=&srs=EPSG%3A7791&bbox=547651%2C4331729%2C547843%2C4331921&format=image%2Fjpeg&width=960&height=960) · [2022 coastal aerial](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3AMosaico_ortofoto_costa_2022&styles=&srs=EPSG%3A7791&bbox=547651%2C4331729%2C547843%2C4331921&format=image%2Fjpeg&width=2400&height=2400) · [2025 aerial](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3AMosaico_ortofoto_2025&styles=&srs=EPSG%3A7791&bbox=547651%2C4331729%2C547843%2C4331921&format=image%2Fjpeg&width=960&height=960) · [All measurements](data/tides) · [Reproduce the tests](src/tides)

These links request the original regional images. The paired bands are in the lower left, southwest of the frame centre. The offset keeps the provider’s centre credits away from the test. The 2022 coastal request has 8 cm pixels. The other detailed requests use 20 cm spacing, which can oversample the underlying photography.

![Nine green-channel cross-sections across the two bands and the intervening pale gap](figures/tides/pair.png)

## What repeats

The two dark strips enclose a pale interval. I chose the pair by eye in the 2022 coastal image of window S30. It differs from S30_06, a short line selected by the automatic first pass near the eastern edge. I checked the pair with the same geometry on every date, after seeing several of the older pictures. The two sampling axes are **12 m apart** over a **44 m test length**. These are settings for the comparison. The actual dark patches broaden, branch and join. The apparent separation does not measure the width of a constructed passage.

At each of 45 stations I asked whether **both** strips were darker than the middle and their respective outer flanks. I compared the median contrast with 11 rotations at the same midpoint. The pair ranked first in 1968, 1997, 2006–08, 2016, 2019, 2022 and 2025. It passed at 41 of 45 stations in 1968 and all 45 in 2022 and 2025. Neither 1954–55 nor 1977–78 yielded a positive median. The 1940–45 layer was blank here. No construction or disappearance date can be read from these gaps.

The same seven products retained positive medians for all 15 combinations of five headings and three lengths from 30 to 60 m. Movement across the bands matters much more. At the original angle, just 84 of 289 nearby whole-metre shifts within ±8 m stayed positive in both wide images. Adjacent stations share pixels. [Results](data/tides/double.csv) · [Sensitivity](data/tides/sensitivity.csv) · [Displacements](data/tides/jitter.csv)

## Searching new areas

The [45 new windows](data/tides/frames.csv) cover 28.8 km² of map area including land, water and some blank edges. The coverage filter used the original [Sentinel windows](data/windows.json) and [WorldCover](https://doi.org/10.5281/zenodo.7254221). New coverage is relative to this project. The selection favoured sheltered-looking edges and small islands. The 2019 and 2022 wide images were requested at 40 cm spacing.

* **Single lines.** Of [317 short fits](data/tides/lines.csv), 28 had positive contrast and beat 11 other directions in both mosaics. The joint longest, S24_03 and S27_06, trace wakes in the 2022 images. The corresponding 2019 contrasts were only 2.00 and 1.28 on a 0–255 scale. An offshore rock edge near S26_01 also recurs amid similar rocks. A direction test can succeed for different reasons on the two dates.
* **Pairs.** No tested neighbouring centre matched the Punta Molentis value in either [wide frame](data/tides/neighbours.csv). A [coarse search](data/tides/transfer.csv) could skip a narrow feature. I reran the comparison at **2 m spacing**, including the original point. The [denser search](data/tides/dense.csv) evaluated 3,223,084 centres at 12 angles, or 38,677,008 approximate tests. A fast first check retained 2,656 for full profiles. Of 125 [positive placements](data/tides/positive.csv) on both dates, 78 clustered within 40 m of the selected centre. Of the other 47, [WorldCover](data/tides/cover.csv) marked 33 as water. The strongest outside fit before that check, in S28, was over trees.
* **Comparison.** Taking the weaker of the two wide-image contrasts gives 27.48 at the chosen point, 30.80 at the best nearby shift and 5.02 at the best passing water centre elsewhere. The grid, spacing, orientation family and score were chosen knowing the target. Neighbours overlap, and some real pairs could fail the first check. This is a comparison of one particular shape across the sampled imagery. It supplies no probability of human origin.

## Evidence for and against construction

**Geology.** The [regional geological service](https://webgis.regione.sardegna.it/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=dbu%3Ageologiaareali&srsName=EPSG%3A7791&bbox=545902%2C4329980%2C549502%2C4333580%2CEPSG%3A7791&outputFormat=application%2Fjson) returns 62 polygons in a 3.6 km square around the pair. I measured the long axis of the minimum-area rectangle of each complete polygon. Among units mapped as granite porphyry, aplite or basaltic dykes (fp, ap, fb), all five within 500 m lie within 5.5° of the test angle. The closest, geologiaareali.39371, differs by only **1.48°**. Its projected width misses the target by 160 m when extended along its own axis. No unit in this query covers the midpoint. This supports an explanation involving similarly oriented rock in the bay without proving continuity with a particular outcrop. See [all 62 measurements](data/tides/geology.csv) and the [geology of the Sàrrabus pluton](https://doi.org/10.1080/17445647.2021.1982032).

**Archaeology and industry.** Two [2017 regional inventories](data/tides/inventories.csv) place the nearest named nuraghe 436 m away. The marker in the landscape inventory is for a tower on land. The [local heritage account](https://idese.cultura.gov.it/place/spiaggia-di-punta-molentis/) also describes granite transport. A [Soprintendenza report on quarry history](https://sardegna.cultura.gov.it/wp-content/uploads/2024/02/D30-2017RELAZ.pdf) traces an application for Is Molentis to 1876. I found no surveyed link between either activity and these bands. Searches in Italian for quarry tracks, loading places, wrecks and submerged remains turned up no secure identification. The inventories are incomplete records of underwater work. [Nearest records](data/tides/nearby.csv)

**Sampling and sonar.** The [University of Cagliari’s 2010 report](https://sites.unica.it/coastalandmarinegeologygroup/files/2017/11/life_providune_report_a2_sic_itb040020_isola_dei_cavoli_serpentara_punta_molentis.pdf#page=18) gives coordinates for an April survey. Of stations LVM09–17, LVM13 was closest, about 51 m from the midpoint and 30 m from the nearer test segment. Its recorded depth of 2 m belongs to the station. These point distances cannot exclude a crossing by an instrument between stations. [Distances](data/tides/stations.csv)

The [ISPRA meadow inventory](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/064947ef-b2ad-4ba4-9531-fe76a7a20101) drew on side-scan sonar, remotely operated vehicles, divers and airborne imagery. The midpoint falls 25.45 m outside the nearest mapped seagrass polygon. Neither the polygon nor the campaign description supplies a geolocated sonar return for the pair. Vegetation on rock remains plausible. [Habitat checks](data/tides/habitat.csv)

**Footage.** In [Tripilare’s snorkelling film at 0:39](https://www.youtube.com/watch?v=TpplbdFLPVw&t=39s), rounded parallel rocks rise next to rippled sand. At [1:33](https://www.youtube.com/watch?v=TpplbdFLPVw&t=93s) the rock margin is irregular. A [drone pass at 1:15](https://www.youtube.com/watch?v=rU12janxzMA&t=75s) shows the sandy neck and neighbouring bay. The two beaches share the same place name, as the [university team explains](https://sites.unica.it/providune/2014/02/17/punta-molentis-introduzione-e-inquadramento-generale/). I could not place the swimmer over the paired bands. The sampled footage provides no identifiable masonry.

The most useful missing observation is a georeferenced traverse across both bands and the intervening strip. A continuous outcrop, living or dead seagrass mat and a row of separate worked stones would look different in section. Any construction would still need independent dating.

## Bruncu Teula and the French leads

In S11 a conspicuous line reaches shore at the mouth of the Boi Cerbus lagoon. [Early Neolithic discoveries on this coast](https://ojs.unica.it/index.php/layers/article/view/3041) made this an interesting lead. A [regional topographic sheet](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3ACTR_1994_2000_GB&styles=&srs=EPSG%3A7791&bbox=449450%2C4333500%2C451850%2C4335900&format=image%2Fjpeg&width=1440&height=1440) labels the fishery. The [official lagoon inventory, p. 38](https://www.sardegnaagricoltura.it/documenti/14_43_20140613123850.pdf#page=38) describes a fixed arrangement of posts and nets and a cooperative concession dating to 1989. A line is already visible in the 1954–55 series. The concession cannot date its first installation. Fishing infrastructure is a strong competing explanation.

For [the previous French lidar targets](ARCS.md), a separate check of 14 IGN aerials yielded different results. In Corsica the rim of ring B was darker than both comparison radii in 30 of 36 directions in [2007](figures/tides/B-2007.jpg), but only ten in [2024](figures/tides/B-2024.jpg). Glare and changing optical conditions prevent a claim that the vegetation moved. At Cabuel the elevated middle was brighter than both flanks at all 21 sampled points in four of seven products, including [2012](figures/tides/C-2012.jpg). It had a positive median in six. These photographs help locate the shelf and still leave its origin unresolved. [French profiles](data/tides/french_profiles.csv)

## Oak piles at Lake Ohrid

![Median oak cross-section for each final ring year in three phases of the underwater excavation](figures/tides/oak.png)

This is an inland comparison from a known submerged settlement in North Macedonia. It provides a way to ask a question that the marine imagery cannot settle. **How much did the size of construction wood change between two securely prehistoric phases?**

[Bolliger and colleagues](https://doi.org/10.1016/j.dendro.2023.126095) established the phases and chronology. I reanalysed their [800-row wood list](https://zenodo.org/records/7882159), restricting the primary comparison to upright, round oak piles from Field 1 with grade-a cross-dating and a definite outer edge. The publication places phase 4a around 1424–1389 BCE and 5a around 1315–1270 BCE. Year labels are relative placements on a radiocarbon-anchored sequence. They carry shared calendar uncertainty.

| Measure | 4a | 5a |
| --- | ---: | ---: |
| Piles meeting these restrictions | 40 | 11 |
| Different final ring years | 14 | 8 |
| Median cross-section across piles | 79 cm² | 201 cm² |
| Median of yearly medians | 87.4 cm² | 207.5 cm² |
| Median ring count across yearly medians | 49 | 104 |

One early year accounts for 11 piles. Giving every represented year equal weight still yields a **2.38-fold difference** in cross-section. Dropping any one year leaves a difference of at least 113 cm². Even among the 50-plus-ring subset, the individual medians are 95 and 201 cm². Ring counts describe preserved wood. They are minimum ages at the sampled height.

The lone intervening phase 4b oak, sample **1177**, has 189 cm² and 78 rings. It exceeds every 4a cross-section under the strict filter. An eroded-edge sample, 1290, exceeds it when that filter is relaxed. The timing of the change therefore remains uncertain. Another later pile, 1482, preserves 184 rings. Its measured sequence spans the whole nominal earlier phase. This shows at least some later timber was already growing during the earlier activity, wherever it grew.

As an exploratory check I relabelled the 22 yearly medians in all 319,770 possible eight-versus-fourteen allocations. For area, 982 were at least as extreme by a two-sided rank sum. This is 0.31% **under exchangeable year labels**. Chronology, wood survival, size selection during sampling, dating success and repeated use of the same source stands can violate that assumption. The comparison was chosen after inspecting the data. The fraction is not the probability of a discovery. The original team also used tree age and growth in grouping the samples. These results do not prove a change in woodland management or date any marine feature.

[Selected records](data/tides/oak.csv) · [Years and sample IDs](data/tides/annual.csv) · [Alternative filters](data/tides/subsets.csv) · [Relabelling results](data/tides/relabel.csv)

I checked the [initial chronology](https://www.sciencedirect.com/science/article/pii/S2352409X21003199), the 2023 paper and supplement, the [underwater excavation chapter](https://link.springer.com/chapter/10.1007/978-3-031-52780-7_6) and indexed work on wood use, including a [later study of the fifth millennium BCE](https://www.sciencedirect.com/science/article/pii/S2352409X26004633). I did not find this year-balanced phase comparison in the material examined. The measurements, dating and discovery of the settlement belong to the excavation teams. Priority for the interpretation is unverified.

[Methods and replay](src/tides) · [Credits](NOTICE.md) · [Earlier survey](ARCS.md)
