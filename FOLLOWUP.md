# Can any of these be called a new ancient site?

**No candidate reaches a defensible 95% confidence of being a previously undocumented ancient human structure.** The most persistent shape survived every acquired date. A separate historical gazetteer changed its archaeological context. Neither result dates the shape.

**[The high-resolution follow-up](ARCHIVE.md)** compares declassified CORONA film, historical and recent aerial photography, finer satellite maps and an independent bathymetric chart. [Open the comparison viewer](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html).

## A second pass in six more years

I held the 26 shortlisted fits and eight named comparisons fixed, added 400 observations from 257 distinct scene IDs in 24 windows, and inspected more detailed imagery for selected cases. Open **Extra dates** on [M716](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/#M716) or any shortlisted record to compare the new scenes. [Download all follow-up tests](data/additional-tests.csv).

For each tile and each of 2018, 2020, 2022, 2023, 2024 and 2026, I queried Earth Search for March–September with a 25% cloud filter and a maximum of 100 returned scenes. I required matching UTM transform and applied reflectance offset. I ranked received scenes by cloud percentage plus 0.8 times missing percentage. The top spring scene (March–May) and top summer or early autumn scene (June–September) were used wherever available. Seven windows yielded only eleven dates. Tile-level selection can leave local cloud and poor water visibility.

There were 306 additional tests on the 26 shortlisted fits. **207 passed, 70 failed the contrast requirement with enough water samples, and 29 lacked coverage.** The eight comparison cases accounted for the other 94 tests. All passes use the original angle, width, position and threshold of 8. No fitting on the extra scenes. This is a stress test on selected examples. The comparison cases were chosen for interpretation and cannot train a probability model.

| Atlas record | Extra passes / attempted | Low coverage | What changed |
| --- | ---: | ---: | --- |
| [M716 · Thasos](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/#M716) | 12 / 12 | 0 | All 17 observations pass. An ancient quarry is nearby. |
| [M631 · Istria](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/#M631) | 11 / 11 | 0 | All 16 available observations pass. Finer imagery shows patchy, rounded features with no clear enclosure. |
| [M1616 · Attica](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/#M1616) | 10 / 12 | 2 | All usable dates pass. Seagrass polygons cross part of the test geometry. |
| [M993 · Cyprus](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/#M993) | 8 / 12 | 2 | Two usable scenes fail. The 1963 aerial mosaic ends before the centre of this feature. |
| [M425 · Calabria](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/#M425) | 8 / 11 | 3 | All usable dates pass, but the diver report cited in the [field notes](FIELDNOTES.md) lacks a precise spatial tie. |
| [M849 · Calp](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/#M849) | 11 / 12 | 1 | All 27 nominal edge points fall within mapped seagrass. |
| [M841 · Magydos](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/#M841) | 7 / 11 | 1 | A documented ancient harbour fails several dates. |
| [M66 · Zarzis](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/#M66) | 0 / 11 | 2 | A high original score and historical report did not predict repeatability. |

## A new association worth checking on Thasos

The 120 m fit at **M716** has a minimum additional contrast of 14.73, and every side retained all nine sampling positions on all twelve extra images. It sits 3,749 m from the nearest Ancient Ports point and 4,043 m from the nearest Pleiades point.

A third reference materially changes the interpretation. I compared all 591 matches to 792 coordinate pairs read from Ben Russell’s [2013 quarry gazetteer](https://www.pure.ed.ac.uk/ws/portalfiles/portal/22121289/Stone_Quarries_Database_1.0.pdf#page=45). Sixteen fell within 1 km of a quarry point, including two of the 26 shortlisted matches. Both are on Thasos. M716 is approximately **439 m from Papalimani** and [M809](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/#M809) is **631 m from Glyfada**. The [Oxford database notes](https://oxrep.classics.ox.ac.uk/databases/stone_quarries_database/372to392/) explicitly warn that quarry locations are approximate. These are broad local associations.

A [French study of Thasian marble extraction](https://www.recercat.cat/bitstream/handle/2072/337437/53.81_Canteras.pdf?isAllowed=y&sequence=1#page=61) discusses Papalimani and Glyfada among sites where stone moved from working faces to ships. That activity is already published. Other matches cluster on the same coast, including M1280, 314 m from the Papalimani point, and M348, 199 m from Glyfada. Those associations could all arise from rocky coasts and shallow shelves that favour both quarries and image contrast.

I inspected the coast in [Esri World Imagery](https://www.arcgis.com/apps/mapviewer/index.html?center=24.666203,40.786837&level=17&basemap=satellite). Short projections from the developed shore and separate irregular dark patches are visible. I could not trace a continuous built perimeter or a distinctive sequence of dressed blocks. A comparison with a georeferenced quarry loading plan, pre-development aerial imagery and a high-resolution bathymetric survey would distinguish a working waterfront from an adjacent natural pattern. Calling this a new ancient loading installation would go beyond the evidence.

## Alternative explanations tested

* **Marine habitat.** I checked an [EMODnet-derived Posidonia layer](https://services7.arcgis.com/5pKbptIoe9eadvgQ/arcgis/rest/services/Posidonia_oceanica_2022/FeatureServer/1) near all 34 fits. For returned polygons I compared the 27 nominal edge samples with the 27 inner and 27 outer samples in the same UTM grid. At M1616 the counts inside polygons were 9, 1 and 5 respectively. At M849 they were 27, 19 and 24. Even the known Amathus comparison had 23 edge points within polygons. Mapped habitat can coexist with archaeology, and absent polygons can indicate missing mapping. These checks flag a confounder. Geometry is generalized, with a requested simplification tolerance of 0.00002 degrees. See [habitat.py](src/habitat.py).
* **Older and finer imagery.** I inspected [Cyprus DLS](https://eservices.dls.moi.gov.cy/arcgis/rest/services/BASEMAPS/Imagery_Orthophoto_1963/MapServer) coverage at the northern Cyprus candidates and Salamis. The 1963 images show the reef and lagoon at Salamis, with insufficient evidence for dating individual cuttings. Coverage falls away offshore near M993. [Spanish PNOA](https://www.ign.es/wms-inspire/pnoa-ma?service=WMS&request=GetCapabilities), [French IGN](https://data.geopf.fr/wms-r/wms?SERVICE=WMS&REQUEST=GetCapabilities) and [Croatian DGU](https://geoportal.dgu.hr/) provided additional coastline checks. At Calp the finer images show irregular dark margins. At Cannes there is a plausible utility route. At Kaštela, groynes and the modern waterfront complicate attribution. Finer visual checks at Iunca and Zarzis did not establish the proposed ancient jetties.
* **Research history.** The [documentary leads](FIELDNOTES.md) distinguish unanswered questions at known sites from observations made by this search. A proposal still lacking physical verification cannot supply a date to a nearby pixel.

## Why a 95% discovery claim remains unsupported

The repeated observations test optical persistence. They share the same underlying seabed and sensor family. A persistent natural reef, modern foundation or habitat boundary can pass every date. Selecting the best of many matches also favours spectacular extremes. A confidence interval on a repeat rate would answer a different question.

A defensible identification would need direct structural evidence, a chronological link specific to that structure, and a novelty check against local site files and unpublished surveys. A numerical probability would also require a validated comparison set for the same search conditions, with independently dated positives and non-ancient negatives. Neither the gazetteers nor the available images supply those labels. The strongest result here is a reproducible lead for specialists to evaluate.

Run [longitudinal.py](src/longitudinal.py) against [the frozen follow-up manifest](data/additional-scenes.json) to regenerate the 34 image strips and the table. Contains modified Copernicus Sentinel data (2018, 2020, 2022–2024, 2026). See [source credits](NOTICE.md).
