# The drowned lagoon

**[Follow-up on the Giens bowl](TRACES.md)** · The original field report, historical soundings and a new search around the coring transect.

[Explore six locations](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/banks.html) · [Tables](data/banks) · [Replay the measurements](src/banks) · [Previous search](RELIEF.md)

**No new pre-1200 BCE site is established.** The best historical lead is a reported late Neolithic bowl from L’Almanarre. The original divers did search. Cores support an ancient lagoon, but the archaeologists did not find the proposed settlement. The new terrain analysis tests where that interpretation runs into trouble. It also finds repeatable relief off Agde.

## Lavezzu and Podkujni

The [37.5 m Lavezzu ridge](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/relief.html#1224_6048-20210331-001) remains unverified underwater. A [local snorkeling guide](https://www.snorkeling-report.com/fr/spot/snorkeling-cala-della-chiesa-iles-lavezzi/) describes sand in the northern channel, granite and seagrass. It includes a map and underwater stills. A bay name alone cannot tie an image to the line.

I sampled four streams, seeking a continuous approach from recognizable rocks to the bottom, a GPS track or a unique match to the ridge. The following are examples from the samples. I did not check every frame. None of these clips establishes the location of the camera on the ridge.

| Public stream | Observations |
|---|---|
| [Sébastien Barrio](https://www.youtube.com/watch?v=CTtAIC1qAV8&t=19s) | Fish and a low ledge around 0:19, rocks at 1:57 and a sandy floor around 2:58. No scale or traverse located. |
| [Gianni Melilli](https://www.youtube.com/watch?v=pftYrRNoPGw&t=6s) | Sand at the edge of a meadow at 0:06, sand again at 3:04. The contrast resembles many Mediterranean coves. |
| [Plongée aux îles Lavezzi](https://www.youtube.com/watch?v=y1HyXOfoJJ4&t=173s) | Rock and open water near 2:54, a rocky slope and fish around 3:44. No identifiable shoreline at those times. |
| [Olivier Hoarau](https://www.youtube.com/watch?v=zvNVIV4_8-4&t=21s) | A beach with boulders at 0:21, sand at 0:43 and seagrass around 2:09. The [filmmaker describes](https://olivier.hoarau.org/?p=5374) combining Lavezzo and Pietra. A cut can change islands. |

**Where observers actually went.** I measured point-to-segment distances in Lambert-93, including the ends. [OFB queries](data/banks/ofb.csv) covered a 2.8 km square. FR9400591 returned 99 stations, including 95 boat and four freediving observations. The nearest, FR9400591_167, was 140.33 m away and recorded rock at 13 m on 1 October 2011. The nearest freedive, FR9400591_074, was 1,142.83 m away. FR9402015 had no stations in the box. The EBQI point was 1,414 m away. [Station ledger](data/banks/stations.csv) records distance to the ridge for Lavezzu and distances to the explicit reference points in [ofb.py](src/banks/ofb.py) for the two mainland tests. A depth of 99999 in the source is missing information.

I also screened [iNaturalist](https://api.inaturalist.org/v1/observations?swlat=41.344&swlng=9.251&nelat=41.347&nelng=9.255&photos=true&per_page=200) and [GBIF](https://api.gbif.org/v1/occurrence/search?decimalLongitude=9.251%2C9.255&decimalLatitude=41.344%2C41.347&mediaType=StillImage&limit=300) for pictures in the inlet. The searches returned 62 and 48 records on 16 December 2026. They overlap. The [nearest iNaturalist record](https://www.inaturalist.org/observations/403297662) plots 21 m from the line with 1,846 m reported uncertainty. [Another](https://www.inaturalist.org/observations/28844) plots 47 m away without a reported accuracy. The [nearest GBIF position](https://www.gbif.org/occurrence/4935681115) is 77 m away with 3,042 m uncertainty. These live catalogues can change.

**Podkujni.** A request for a free data extract, supporting imagery and permission to publish a derived profile was sent to the Croatian Hydrographic Institute for OHI_2017_037. No survey soundings were available for this release. The [earlier analysis](RELIEF.md#podkujni-unije) remains a footprint check.

## L’Almanarre, western Giens

[View the three depressions](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/banks.html#north) · [Shallow bank](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/banks.html#south)

After examining the southern Giens relief, I found [Luc Long’s 2004 report, pp. 52–53, §4](https://portcros-parcnational.fr/sites/port_cros/files/451a24bba562124d08858ebdf5455523.pdf#page=6). In 1996 J. Warin recovered a handmade bowl with traces of carbonization and charcoal. Long tentatively dates it by form to about 2500–1800 BCE. Divers and exploratory soundings at 5–6 m did not establish an occupation. Cores indicated an old barrier and sheltered sediment. [Vella and colleagues, pp. 44–45, figs. 4–5](https://www.ancientportsantiques.com/wp-content/uploads/Documents/PLACES/France/Camargue/FosLauronsOlbia-Vella2000.pdf#page=7) describe the Neolithic lagoon and reworked shells. The figure is regional. The bowl’s exact location and a direct radiocarbon age for it are missing from these sources. There is no evidence in them that a lack of funding ended the work.

The western strip overlaps a coarse earlier atlas footprint. It is a separate high-resolution follow-up, excluded from the new-area count. The selected western tile metadata identify a SHOALS 3000 survey spanning 30 September to 2 October 2007. The product label is 2015.

**Test 1. Could the most conspicuous hollows be settlement remains?** There is a broad shelf and a row of depressions in its lee. In a seven-metre-wide section at northing 6224350 the grid drops from −3.02 m to −5.52 m between eastings 954700 and 954780. Corresponding point medians are −2.97 and −5.53 m from six and two points. These points helped make the grid. [All three sections](data/banks/sections.csv) use five-metre-wide bins.

The [2001 engineering survey, pp. 186 and 194](https://lacroix.univ-tln.fr/Almanarre_files/ERAMM101.pdf#page=194) describes a sandstone ledge and maps its breach. [Boisseaux 2021, p. 11, fig. 10](https://fvane.fr/wp-content/uploads/2025/08/2021_12_14_rapport_ig_tombolo_ouest1.pdf#page=11) identifies three former sand extraction pits here. Their layout relative to the breach, road and saltworks agrees with the terrain. The figure uses a marine datum. I compared shape and setting, without equating its labelled depths to IGN69.

| Low, north to south | Approximate width × height | Median grid elevation |
|---|---:|---:|
| 1 | 79 × 106 m | −5.40 m |
| 2 | 78 × 95 m | −5.45 m |
| 3 | 119 × 71 m | −5.32 m |

These are bounding boxes at an exploratory −5.15 m cutoff. A five-by-five opening removes narrow connections. I retained components of at least 1,000 nodes. [Varying the cutoff](data/banks/lows.csv) gives three at −5.10, −5.15 and −5.20 m, two at −5.05 m and four at −5.25 m. The pit interpretation rests on the engineering evidence. I cannot place the original bowl in any pit.

**Test 2. Was the surface plausibly exposed?** [Devillers et al. 2007, fig. 3](https://www.ancientportsantiques.com/wp-content/uploads/Documents/PLACES/France/Frejus-Devillers2007.pdf#page=6) plot regional late Neolithic and Bronze Age shore indicators around 1–1.6 m below modern zero. The early points are regional analogues. They are not local dates for a modern height. A modern depth of 5–6 m alone gives little reason to infer dry habitation in the proposed period.

Across 3,900 east–west profiles I used a five-metre median filter and sampled 375 nodes per row, 76–450 m west of a shoreline proxy. The proxy is the first value ≥ −0.3 m approaching from the west. Of [1,462,500 samples](data/banks/corridor.csv), 308,353 lie at −6 to −5 m. Only 631, 3,318 and 19,952 reach −1.2, −1.6 and −2.0 m respectively. Of the 3,318 at the middle threshold, [2,107 fall in mapped Posidonia beds](data/banks/cover.csv) and 1,036 in one mapped patch of dead seagrass mat. The [habitat inventory](https://www.data.gouv.fr/datasets/habitats-marins-du-site-natura-2000-fr9301613-rade-dhyeres-etat-2006-2012-polygone) describes a modern surface. The coast has eroded, vegetation has grown and sediment has moved. This screen neither reconstructs the old land surface nor rules out buried material.

The strongest next test would be to recover Warin’s original find sheet and the positions and stratigraphy of Long and Vella’s cores, then compare them with the mapped disturbances. Any surviving carbonized residue would require contextual and laboratory assessment. Dating the bowl would still leave its relationship to a settlement unresolved.

## New coverage

The project downloaded 451 one-metre terrain grid members. I compared whole 1 km squares to the earlier project windows, archival frames, Croatian and Catalan searches and the Corsica release. [The non-overlapping subset](data/banks/cells.csv) contains 252 files covering 244 unique squares. Of these, 140 contained at least one sample strictly between −15 and −2.6 m. The union contains 26,221,973 such grid positions, equivalent to about 26.22 km² at this spacing. These are interpolated grid positions, not independent returns. The minimum computed gap is 8.27 m from previous bounding polygons. Small gaps are sensitive to georeferencing. New area here means new to this project.

The existing [ridge detector](src/relief/scan.py) produced 1,612 [line segments](data/banks/ridges.csv). The [pair screen](src/banks/search.py) produced [41 parallel pairs and two possible corners](data/banks/pairs.csv). Segments overlap and can trace the same feature. One corner falls in a sharply faceted model area by a harbour, the other in diffuse seabed texture. Neither outlines an enclosure. The search is biased toward raised straight forms. Buried occupation, eroded surfaces and small postholes can escape detection.

## Repeat surveys

[Shallower Agde example](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/banks.html#agde4) · [Offshore cluster](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/banks.html#agde3) · [All point tests](data/banks/retest.csv)

I kept all 87 candidate axes from the Languedoc 2014–15 product fixed and looked up the 2011 survey's original points. I compared three parallel 3 m wide strips, along the inner 90% of the segment, centred at offsets −4, 0 and +4 m. With three or more points per strip, the statistic is the middle median minus the higher side median. At tile edges only points in the target tile are used. Of 28 evaluable axes, seven cleared 0.15 m. The other 59 of 87 lacked adequate sampling. Missing coverage counts as unknown.

For [local comparisons](data/banks/offsets.csv), I translated the entire three-strip pattern sideways by ±15, ±25, ±35 and ±45 m, without refitting. [27 targets](data/banks/matched.csv) had at least one usable comparison. Six of those 27 cleared 0.15 m, compared with one of 139 usable offset tests for those same targets. This exploratory contrast supports persistence of some relief. It is not a statistical confidence in age or origin. The offsets share local conditions and differ in data availability. Three positive lines are within about 46 m of one another.

The shallow example, 0738_6242-20151124-015, is 18.77 m long. The earlier point medians are −5.36, −5.05 and −5.58 m from 3, 5 and 4 positions. The [Agde dive guide](https://www.capdagde.com/app/uploads/2022/12/guide3d-sous-marin-tables.pdf#page=1) lists Les Battuts nearby. The [1998 inventory](https://www.culture.gouv.fr/mc/content/download/264381/file/BS_DRASSM_1998.pdf?inLanguage=fre-FR&version=2#page=27) records both a fisherman's find and wreck material in the broader sector. [DRASSM 2011](https://www.culture.gouv.fr/mc/content/download/142203/file/BS_DRASSM_2011.pdf?inLanguage=fre-FR&version=3#page=26) documents earlier bathymetric investigation at Rochelongue. None establishes a link between this particular rise and a dated construction.

## Southern Giens and Cassis

[Giens](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/banks.html#giens) · [Cassis](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/banks.html#cassis)

The highest score in the new search is a 41.25 m axis south of Giens. Its median central height in the XYZ file is 0.845 m above the higher side. The point files and grids here share a HAWKEYE IIb campaign from 5–7 October 2010. In the two adjacent squares, 171 of 204 evaluable axes exceed 0.15 m in the point data. This checks interpolation, not persistence across surveys. The [habitat overlap](data/banks/cover.csv) is 7,866 positions in mapped Posidonia out of 8,405 positions tested on 205 axes. All 41 on the leading axis are included. Plant structure, natural bedforms and survey effects remain viable.

Off Cassis, curved bands continue toward shore in the 1950–65 and current photographs. Local [geological mapping](https://boutique.brgm.fr/sites/default/files/media/documents/GEO050K_CART_1044_NOTICE.pdf#page=67) describes layered quartz-bearing limestone at Pointe des Lombards. Rock bedding offers a plausible explanation. The photographs alone cannot establish lithology.

**Evidence standard.** A new discovery would require independent evidence of human construction or occupation, a secure pre-1200 BCE date linked to it and checks against existing records. The old bowl is already published. The new work consists of the terrain, habitat and point-cloud comparisons. There is no calibrated archaeological probability model here.

[Sources and attribution](NOTICE.md) · [Archive member hashes](data/banks/members.csv) · [Aerial service requests](data/banks/photos.csv) · [Reproduction instructions](src/banks/README.md)
