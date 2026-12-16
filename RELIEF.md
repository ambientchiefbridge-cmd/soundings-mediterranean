# Podkujni and the ridge at Lavezzu

[Follow-up on the data request, snorkeling films and field stations](BANKS.md#lavezzu-and-podkujni)

[Move a cross-section across 12 ridges](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/relief.html) · [Podkujni overlay](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/relief.html#podkujni) · [Measurements](data/relief) · [Code](src/relief)

**No new pre-1200 BCE archaeological site meets the requested 95% confidence threshold.** The most informative new observation is a measurable ridge across a narrow inlet at Cala della Chiesa on Lavezzu, Corsica. Two groups of laser returns show the same local rise. A natural rock outcrop remains plausible. At Podkujni the 2017 survey boundary contains the whole photographic feature, but the actual depth points remain unavailable.

## Podkujni, Unije

**Correction to the [earlier report](CROSSINGS.md).** The line is darker than its surroundings. I previously called it bright because I read a positive contrast score as brightness. For this fit the detector multiplies brightness by −1. Rechecking the 2011, 2014–16, 2018, 2022 and 2024 series finds a darker centre than both flanks at [202 of 205 sample positions](data/relief/pod-light.csv). These are correlated samples along a previously selected line. They cannot show what it is made of.

| Question | Result |
|---|---|
| Did the survey reach the line? | [HHI record 239](https://services8.arcgis.com/tDYJmhP975urQUZt/arcgis/rest/services/HHI_izmjere_view1/FeatureServer/0/query?where=recids%3D%27OHI_2017_037%27&outFields=*&returnGeometry=true&outSR=3765&f=pjson) names Sridnja d.o.o. and gives 31 August 2017 as the end date. All 59.9 m of Q063-L02 are inside the survey outline. Minimum clearance to the boundary is 22.0 m. A footprint can contain unsounded gaps. |
| Is the depth file available? | The [catalogue layer](https://services8.arcgis.com/tDYJmhP975urQUZt/arcgis/rest/services/HHI_izmjere_view1/FeatureServer/0?f=pjson) has five fields, no attachment support and no related tables. I could not retrieve the soundings, a field sheet, acquisition lines or an acoustic image. The record does not establish which sensor was used. The [HHI survey office](https://www.hhi.hr/en/about-us/contact) is the direct source to ask for OHI_2017_037. |
| Could the mooring installation explain the feature? | The 2011 photo predates the [November 2015 plan, sheet on PDF p. 103](https://www2.pgz.hr/pozivi_skupstina/13-17/skupstina28/zap28.pdf#page=103), [2016 concession for 20 vessels](https://sn.pgz.hr/default.asp?Link=odluke&izdanje=987&mjesto=00001&odluka=142) and [September 2017 notice, item 20](https://www.hhi.hr/Portals/0/adam/HHI/DK9qpclRN0Kb3EsAIjiLKg/PdfView/ozp201709.pdf#page=9). Only about 1 m of the southern end touches one proposed field. The other field misses by 49 m. Earlier anchoring, sediment, vegetation or a submerged rock boundary are still possible. |
| Did underwater footage verify it? | No geolocatable underwater sequence was verified. The [eNavtika film](https://www.youtube.com/watch?v=25uydzNQm6I) is presented as an [aerial view](https://enavtika.si/sl/novice/novice/8227-sidrisce-podkujni-varno-zavetje-na-otoku-unije). [Buoyfriend](https://www.youtube.com/watch?v=kzxEnLrIR5g) also describes an aerial tour. This classification relies on the publishers' descriptions. Searches included Podkujni, Potkujni, Unije and local sailing, swimming and diving terms. General anchorage depths and seabed descriptions are not spatially tied to the mark. |

**Coverage checks.** The [request list](data/relief/catalogues.csv) includes an HHI OPO query and NOAA NCEI multibeam, bathymetric trackline, side-scan, sub-bottom and crowdsourced data queries. All six returned zero in the bay box. The separate HHI raster catalogue returned ho490, a 1968 sheet at 1:10,000. For the 2024 EMODnet source areas returned, the closest footprint was croatia2003, 528 m away. I could not retrieve a usable image from the [county 1968 orthophoto service](https://gis-portal.pgz.hr/server/rest/services/PODLOGE/DOF_1968/MapServer). The old chart index and the aerial service are different sources. None of these results proves that no imagery exists.

**Geometry.** The [eight plan vertices](data/relief/plan.csv) use Gauss–Krüger coordinates. The comparison interprets them as MGI 1901 / Balkans zone 5, EPSG:8677, with the Croatian MGI 1901 to ETRS89 (2) operation to EPSG:3765. The [computed overlap](data/relief/podkujni.csv) is comparable to the uncertainty in that transformation. The plan is a concession boundary, not a measurement of where anchors were installed.

## Lavezzu, Corsica

[Inspect the inlet](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/relief.html#1224_6048-20210331-001) · [Laser measurements](data/relief/points.csv) · [By time and sensor](data/relief/passes.csv) · [Six sections per pass](data/relief/sixths.csv)

The first pass was a search of elevation grids. The Lavezzu feature stood out because it spans part of an inlet between rocky shores. The fitted section is 37.5 m long. On 9 February 2018 the instrument crossed the area twice within nine minutes. Both groups of sampled underwater returns have a higher median centre than either parallel band. Elevations are metres relative to IGN78. They are not navigational depths.

| First sampled UTC | −4 m | Centre | +4 m | Returns within ±6 m |
|---|---:|---:|---:|---:|
| 09:09:43 | −3.98 | −3.58 | −4.91 | 898 |
| 09:17:58 | −4.08 | −3.665 | −4.99 | 227 |

The central 90% of the fit was further split into six equal lengths. **The two middle sections rise about 1.3 m above the higher flank in both passes.** The four outer sections show much weaker relief, from −0.04 to +0.29 m relative to that flank. The second pass includes as few as two centre returns in one outer section. This supports a pronounced high in the middle. It weakens the idea of a continuous, uniform wall.

The [Shom documentation](https://services.data.shom.fr/static/specifications/Readme-Produit-maritime-Litto3DCorse-2017-2018.pdf#page=2) reports 95% shallow-channel precision better than 2 m horizontally and 0.4 m vertically. The sampled bands are narrow and geographic registration matters. The point groups share the instrument and flight day with the selected terrain model. Their agreement tests whether the gridded rise is visible in source returns. It is not independent dating evidence.

### What was known, and where work stopped

* The [reserve's archaeological inventory](https://pmi.oec.fr/Patrimoine_historique_page_92_1%2C204.htm) documents Late Neolithic activity on Lavezzu. The [regional park report, printed pp. 37–41](https://www.pnr.corsica/uploads/e1dbe99661d74849daada6cd21da7be0.pdf#page=44) places the 1974 shelter excavation above Cala Lazzarina, away from this northern inlet. The 1987–88 team at Santa Maria chapel recorded that it ran out of time for deeper excavation and left markers for future work. The question left open concerned deeper deposits on land. I found no evidence that either team proposed this underwater ridge. The possibility of later work cannot be excluded.
* In the [OFB and University of Corsica habitat inventory](https://www.data.gouv.fr/datasets/carthamed-volet-corse-cartographie-continue-des-habitats-marins-en-corse), sector 4B uses 2010–11 photo interpretation here. Of 41 fixed positions on the axis, 24 fall in rock with algae, 12 in sand and five in seagrass. The rocky polygon records direct observation at multiple locations. The record does not locate those observations on the ridge. The [local snorkelling description](https://www.snorkeling-report.com/fr/spot/snorkeling-cala-della-chiesa-iles-lavezzi/) also describes granite, sand and seagrass. A rock sill or a boundary in that habitat could produce this shape.
* [Cores at Piantarella, pp. 15–16](https://www.vliz.be/imisdocs/publications/61/357161.pdf#page=15) indicate relative sea level about 3.3 ± 0.6 m below modern mean sea level around 6,600 years ago. This is a regional analogue. Local vertical datums, sediment and erosion preclude a direct match. Even an exact shoreline history would not show that people built anything on it.

No identified study dates this feature. I found no evidence of cut or laid stone, a diagnostic building plan, associated artefacts in place or a sealed deposit. No publication match in the checked sources would by itself establish novelty.

## The wider search

The [21 Shom packages](data/relief/packages.csv) are a purposive sample of southern, northern and eastern coasts. They are not a complete or random sample of Corsica. The [previous searches](data/relief/separation.csv) were at least 23.1 km away in the projected footprint comparison. The calculation uses prior Sentinel, Iunca, archive, Catalonia and both Croatian window manifests.

| Stage | Scope |
|---|---|
| [Litto3D](https://diffusion.shom.fr/l3d-mar-corse-2017-2018.html) | 416 one-metre grid files at 402 distinct kilometre addresses. Overlapping versions at the same address were unioned for area. 41,294,208 grid positions met the −15 to −2.6 m elevation screen, about 41.3 km². This is an elevation proxy, not a surveyed archaeological area. |
| [Ridges](data/relief/ridges.csv) | 8,663 fits. The same outcrop or meadow edge can produce many fits. [Geometry checks](data/relief/pairs.csv) selected 136 roughly parallel pairs and 20 possible corners. |
| [Aerial comparisons](data/relief/photos.csv) | 31 marks, three IGN series each, 93 responses. One was blank. The archive bands are 1950–65 and 1980–95. The current mosaic can include several dates. Glare, waves, water clarity and registration errors limit comparison. The viewer presents 12 marks with 35 photographs. |
| [Mapped habitats](data/relief/habitat.csv) | Ten selected axes, 41 positions each with four parallel samples. Minus and plus follow the normal (−sin θ, cos θ) in projected coordinates. The two Lavezzu layers overlap and must not be added. |
| Source measurements | 10,264 class 40 returns retained for six fits. These are the manufacturer's last underwater returns. Classification errors and vegetation are possible. |

The [Biguglia bend](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/relief.html#1233_6190-20210415-019) illustrates the problem with corners. All 41 positions along one arm are mapped as *Posidonia*. Four metres to one side, all 41 are mapped as sand. That sector explicitly uses laser corrections and is not independent of the bathymetry. It provides an alternative explanation, not a field identification.

### Replay

Install [requirements](requirements.txt) and run from the checkout root.

```sh
python src/relief/check.py
python src/relief/compare.py
python src/relief/build.py
```

The following optional checks contact the original services. Allow several gigabytes of disk and memory for the complete replay. Data providers may revise their files.

```sh
python src/relief/check.py --hhi
python src/relief/archive.py --terrain --points
python src/relief/habitat.py
```

[Scan code](src/relief/scan.py) extracts line segments in a difference of Gaussian elevations. For each candidate it seeks a crest within three metres, checks 31 positions against flanks four metres away, and suppresses nearby fits within each input. The score rewards length, local prominence, consistency and low scatter. It has no probability interpretation. The search can miss buried structures, low walls, short segments, tile edges and complex plans. Heights were evaluated after selection, so they cannot calibrate a discovery probability.

[Archive code](src/relief/archive.py) uses half-open byte ranges in the published 7z packages. The [member index](data/relief/members.csv) records stream offsets and CRCs. Grid files are also SHA-256 checked. Four point files were reconstructed with full member CRC checks. In the much larger Lavezzu point file, 48 evenly spaced [compressed windows](data/relief/strips.csv) of 2,050,000 bytes were sampled from dictionary resets, dropping incomplete rows. These windows have individual hashes. They do not constitute random spatial sampling or a complete point cloud. Groups split at gaps longer than 20 seconds. Each median band extends 0.8 m either side of its specified offset. The small .npy arrays in the release are north-up 181 × 181 extracts in centimetres centred at the closest grid node, with −32768 denoting no coverage. The viewer interpolates sections at the unrounded mark positions.

[Source notes and licences](NOTICE.md) · [Catalogue requests](data/relief/catalogues.csv) · [Habitat queries](data/relief/maps.csv) · [Grid checksums](data/relief/grids.csv)
