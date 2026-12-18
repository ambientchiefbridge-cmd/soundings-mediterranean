# Looking for occupied Ice Age caves on Puglia’s drowned shelf

**Result — inconclusive.** The strongest lead for preserved deposits is Grotta delle Corvine. The strongest archival lead for human material is Grotta dei Cocci. Both caves were already registered. I found no securely dated evidence of people inside either cave. Nothing reaches 95% confidence in a new Pleistocene occupation.

[Measurements](../../data/furno) · [Code and replay](../../src/furno) · [Sources and rights](../../NOTICE.md#puglia) · [Full-size map](../../figures/furno/shelf.png)

![Modern seabed at a hypothetical low stand and distances from eight reference points](../../figures/furno/shelf.png)

## The land between the caves and the sea

At the Last Glacial Maximum, a group walking from the present mouth of Grotta del Cavallo toward the nearest coast might have crossed roughly 16 km of additional land. A route from Grotta del Diavolo near Leuca might have been only 4 to 5 km. That difference matters for choosing places to look for camps, especially near freshwater outlets and rock shelters. An occupied shelter need never have had a visible wall.

The numbers are straight-line distances to connected sea cells under a −120 m scenario, using [EMODnet DTM 2024](https://doi.org/10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1) and the local low stand discussed by [De Giosa and colleagues](https://www.mdpi.com/2073-4441/11/11/2409). At Corvine, changing the level from −110 to −130 m moves that estimate from 15.2 to 16.0 km. At Torre Testa it moves from 12.5 to 27.1 km. The Adriatic result is particularly sensitive to the assumed level and has poor interpolation metadata. See [all 78 scenarios](../../data/furno/levels.csv). Modern relief, grid spacing of about 90 by 116 m, lowest astronomical tide as vertical reference, erosion, sediment fill and crustal motion all limit how precisely these lines represent a former coastline. No age is assigned to the shallower contours.

## What the records actually support

### Corvine, PU 994

The [Puglia cave register](https://catasto.fspuglia.it/2026/04/01/elenco-cavita-naturali/) places its submerged entrance about 122 m in plan from Grotta del Cavallo. The [1999 inventory, entry E4 and figure 18](https://ftarantino.altervista.org/alterpages/files/LEGROTTECOSTIEREDELSALENTO.pdf#page=44) gives an alternative position about 61 m away, or 163 m from Cavallo. Both positions fall over water-like pixels in five colour products. The 1997 series is monochrome. [Comparison](../../data/furno/positions.csv). These are distances between published points. The entrance itself is obscured from above.

* **People nearby.** [Nardò’s Museum of Prehistory](https://museodellapreistoria.com/museo/giacimenti/grotta-del-cavallo/) describes occupations at Cavallo around 70,000, 45,000 and 13,000 years ago. The [national catalogue](https://catalogo.beniculturali.it/detail/ArchitecturalOrLandscapeHeritage/1600389915) and [research on the Uluzzian layers](https://www.nature.com/articles/nature10617) document the context. These dates belong to Cavallo.
* **A prior hypothesis.** A [2017 dive account](https://www.underwatertales.net/en/2017/10/03/salentu_-lu-sole-lu-mare-lu-ientu-side-2/) already speculated about people living at Corvine. Its archaeological examples are other caves. [Divers describe](https://www.costadelsud.it/le-nostre-immersioni/) a large entrance at about 12 m depth, internal chambers, stalactites and calcite flows. Air pockets complicate interpretation. Those formations alone cannot establish a walkable floor, an occupation or its age. [Dive video lead](https://www.youtube.com/watch?v=Qw--sihY3l0) linked for context only.
* **A lead outside archaeology.** [Marine biologists](https://www.museoparenzan.it/esplora-il-museo/zoologia-e-biologia-marina/) and [tardigrade researchers](https://www.tardigrada.net/newsletter/images/symposia/11_Booklet.pdf#page=39) have already sampled this cave. [Coarse sand is recorded](https://www.researchgate.net/publication/283352715_The_Zoogeography_of_Marine_Tardigrada). Biology samples can help locate previous observations of the floor. I found no documentation of an intact buried land surface in those samples.

The most useful evidence would be a surveyed section showing a protected sediment pocket beneath a dated calcite seal and documented tools or hearth material within it. A loose flake in the entrance could have moved downslope.

### Grotta dei Cocci, PU 1722

This separate Nardò cavity is about 525 m from Cavallo in plan. An [individual record in the regional federation’s GIS](https://wms.qgiscloud.com/catasto_fsp/Catasto_Cavita_Puglia_2025?SERVICE=WFS&VERSION=1.1.0&REQUEST=GetFeature&TYPENAME=naturali&OUTPUTFORMAT=GeoJSON&SRSNAME=EPSG:4326&FEATUREID=naturali.1555) dated 7 November 2014 records sherds at its entrance and says the University of Salento was investigating their date. The [official mapping portal](https://catasto.fspuglia.it/) links the service. Check the code PU_1722 since server feature IDs may change. The linked archive returned HTTP 403. I could not verify a date, collection number, associated layer or current project status. I found no basis for saying the investigators abandoned it.

The [archaeological inventory by Valchera and colleagues](https://www.academia.edu/2563858/Carta_Archeologica_della_fascia_costiera_tra_Torre_Inserraglio_e_Torre_del_Fiume), entries 29–30, reports Paleolithic flint on the promontory between Uluzzo and Porto Selvaggio in the 1960s and additional flakes along paths in 1999. The authors raise downslope wash for the first group. The inventory does not place either group inside PU 1722. The cave’s name alone supplies no chronology. A pottery identification could advance the later prehistoric search while leaving the Ice Age question open.

I checked 2,400 feature records for both water and antiquity terms. Of 285 water matches and 185 antiquity matches, eight had both. [Keyword flags](../../data/furno/lexicon.csv). Several refer to geology or place names. PU 525 and 942 are just 5.6 m apart horizontally at the Cipolliane cliffs. The register explicitly assigns the Paleolithic deposit to the **upper terrestrial** cave. This is why proximity alone is unsafe.

## Testing the search against real caves

I started with ten named reference entries across Monopoli, Castro, Leuca, Cipolliane and Nardò. These include shelters and cave complexes of different ages. The federation list yielded 2,559 usable, deduplicated coordinate records across 2,416 numbers. There were 39 additional points representing 35 numbers within 600 m. Four points passed a strict blue-water test across the 2006, 2019 and 2022 photographs, versus 92 of 312 positions shifted 50 m. They were PU 975, 993, 994 and 1722. A blue centre often just finds open water.

At **Tre Porte**, a known semi-submerged cave, the registered point actually gives zero median blue coverage. The terrain above the entrance obscures the cave. [Strani and colleagues](https://iris.uniroma1.it/bitstream/11573/1639929/1/Strani_Equids_2022.pdf#page=10) document horse remains with Middle Paleolithic artifacts from level F in the Antro del Bambino chamber. The same complex has chambers with different depositional histories. This is a real occupation already in the literature.

I changed the test to look for both a water-like patch and a contrasting patch within 30 m of the point. The comparison uses submerged or partly submerged entries in [Onorato et al.](https://ese-journals.unisalento.it/index.php/thalassiasal/article/view/i15910725v23p67) and eight shifted locations per point.

| Group | Blue centre | Both patches within 30 m |
| --- | ---: | ---: |
| Development, 9 known examples | 2/9 | 9/9 |
| Their shifted positions | 29/72 | 39/72 |
| Additional caves, rule fixed before fetching frames | 4/19 | 17/19 |
| Their shifted positions | 48/152 | 61/152 |

At 20 m the additional results were 14/19 and 35/152. At 40 m they were 17/19 and 90/152. The control points share coastline, imagery and geology. Some fall near real caves. This estimates how often a location looks coastal, **not** the likelihood of human occupation. [Development](../../data/furno/neighbors.csv) · [Additional examples](../../data/furno/validation.csv)

### A likely coordinate error at Rotondella

The two remaining misses were Gattulla at a spa complex and Rotondella, PU 108. The [register](https://catasto.fspuglia.it/2026/04/01/elenco-cavita-naturali/) puts the latter in farmland. Its printed digits are also compatible with degrees, minutes and seconds concatenated into a decimal field. Decoding both axes moves the point 15.05 km, to within 5.8 m of a water-like patch. The [1999 location, entry C8](https://ftarantino.altervista.org/alterpages/files/LEGROTTECOSTIEREDELSALENTO.pdf#page=22), read directly as WGS84, is about 100 m from that hypothesis. Three of eight shifted positions also meet the 30 m test.

The error is plausible. The replacement is **unvalidated**. As a check against coincidental coastal matches I tried the same reinterpretation on all 2,559 points. Just 200 have valid fields on both axes. Ten points move from over 5 km from the sampled shallow grid to within 200 m, including inland sinkholes. This crude check is limited by the grid boundaries. I retained both original misses. [Castro test](../../data/furno/rotunda.csv) · [Alternative interpretations](../../data/furno/alternate.csv)

## Searching beyond known caves

* **Relief.** Twelve 8 km map requests yielded about 202 km² of blue seabed in ten tiles. Two were blank, including the eastern extension at Torre Testa. The 4 m [national lidar and multibeam map](https://geodati.gov.it/geoportale/visualizzazione-metadati/scheda-metadati?metadataid=m_amte%3A299FN3%3Ae9d71f70-5785-4662-fc06-0eac37a01b7c) is a colour rendering. Across 3,717,083 eligible placements, the strongest trough fell between the promontory and islets of Torre Guaceto, matching the [known groundwater-cut valley](https://www.mdpi.com/2073-4441/11/11/2409), figures 4–5. Of 75 retained peaks, 71 had four or more valid shifts and beat them. This comparison reuses the selection image. It establishes no independent significance. The [Torre Testa tools](https://catalogo.beniculturali.it/detail/ArchaeologicalProperty/1600098199) cannot be connected to that channel from these maps.
* **Photographs.** Of 104 squares, 96 were at least 100 m outside this project’s original zone 33 atlas windows. In 4,320,004 eligible placements the 2019 search retained 274 dark bands across 95 squares. Just 115 could be tested in 2016 and 2022 against at least four usable shifts. Of these, 45 were darker than both flanks in the combined test and beat the shifted minimum scores. The two additional bay frames, Uluzzo and Testa, gave 358,297 placements, six retained bands and zero with adequate repeat coverage. These are requested pixel spacings of 0.5 and 0.4 m. Native detail varies.
* **Cross-check.** Only 22 of the 45 had usable map colour at 16 m flank spacing. Two scored above zero versus 15 of 149 shifted positions. Only I031 rank 2 exceeded one green-channel unit, versus zero shifts. It sits on a ragged seabed edge. The broader 28 m comparison was unavailable there, and the nearest municipal sonar contour is 450 m away. At 28 m across the sample, four of 19 were positive versus 17 of 135 shifts. No archaeological interpretation follows.

[Sweep counts](../../data/furno/sweeps.csv) · [Repeat tests](../../data/furno/checks.csv) · [Map overlap](../../data/furno/overlap.csv)

## A separate Bronze Age check at Scalo di Furno

[Alfonso et al.](https://www.researchgate.net/publication/256443974_Ancient_coastal_landscape_of_the_marine_protected_area_of_Porto_Cesareo_Lecce_Italy_Recent_research) place a 17 m submerged wall southwest of the southern fortification remains. A [later account](https://www.researchgate.net/publication/348065676_Approccio_geoarcheologico_per_la_ricostruzione_dei_paesaggi_costieri_e_delle_dinamiche_insediative_nel_Salento_del_II_millennio_aC) gives southeast. Reference points may differ.

Registering [Auriemma’s figure 5](https://hrcak.srce.hr/file/153814#page=5) to the regional 2006 photograph gave a median 0.85 m discrepancy over 1,481 withheld feature matches. The centre of numeral 6 is about 967 m from the [coordinate printed by Picciolo et al., p. 73](https://media.fupress.com/files/pdf/24/13324/36945#page=4). The two images appear to share a photographic base. The accuracy of matching the background cannot be transferred to a manually read label describing a sector. **Qualitative lead / unvalidated.** The nearest of 280 [municipal sonar contours](https://www.comune.portocesareo.le.it/Amministrazione-Trasparente/Pianificazione-e-governo-del-territorio/INDAGINE-BATIMETRICA-DEI-FONDALI-DELLA-RADA-DI-LEVANTE-E-DI-PONENTE) lies about 613 m from the label. The public harbour survey leaves the wall unresolved.

[Figure fit](../../data/furno/locator.csv) · [Sonar comparison](../../data/furno/sonar.csv) · [Original contour archive](../../data/furno/vectors.zip)
