# Why the Menorca detector missed two known sites

**17 December 2026 · Retrospective image test.** Two different problems caused the misses. The first search was centred well away from the surviving remains at Pop Mosquer. At Cap de Forma it crossed the right ground but looked for a narrow stripe where the monument presents a broad, stepped face. Short edge ranking brings both traces into the first two local results. The search of additional coastline remains **inconclusive** for an unknown site built before 1200 BCE.

[Earlier test](artina-and-menorca.md) · [Methods and replay](../../src/sill) · [Full tables](../../data/sill) · [Source credits](../../NOTICE.md#short-coastal-edges)

![Old centre limits in turquoise and six-metre tests in yellow on four 2023 orthophotos. The old search misses the Pop Mosquer plateau.](../../figures/sill/controls.jpg)

The yellow dots show **qualitative lead / unvalidated** interpretations of image features. Their ranks describe which patches a person would inspect first in each circle. The four frames use the first revised search, including a deliberately placed comparison at Cala Morell. The separate island-wide rerun below tests whether the selector could find that headland by itself.

## What broke

**Es Castellet des Pop Mosquer · M040.** [Anglada and colleagues’ survey, pp. 269–270 and figures 3–4](https://dialnet.unirioja.es/descarga/articulo/3421698.pdf#page=4) describes 9–11 m of surviving double-faced wall and an access opening. [The plan](https://ibdigital.uib.es/greenstone/sites/localsite/collect/bolletiSocietatLulliana/index/assoc/BSAL_Tom/_066pdf.dir/BSAL_Tom_066.pdf#page=280) distinguishes the wall from an adjacent dwelling. The UTM point, interpreted as ED50, falls about 50 m north of the old neck centre. Even the closest of 1,395 trial centres was 32.5 m from the short trace read on the aerial. The old orientation sweep was tied to the neck, another difficulty for an oblique wall. No trial was close enough. The new first choice is a roughly 5 m visible edge by the entrance area. I cannot assign it to a particular course of stone. The publication gives 1410–1120 cal BCE for bone sample UBAR-426. That interval spans 1200 BCE and cannot date this edge.

**Cap de Forma · M033.** [Depalmas and colleagues, figure 4 and p. 383](https://www.ancientportsantiques.com/wp-content/uploads/Documents/PLACES/Spain-Portugal/CapForma-Depalmas2015.pdf#page=4) show an inclined face about 33 m long, a later lookout and a cistern. There were 58 eligible old placements near the western section by our distance and angle rule. The best had just 5 of the required 12 common contrast stations. Forcing the old test onto the new second-ranked edge still gives only **4/17** across three photos. A wall face can be bright on one side and dark on the other. Requiring a centre brighter or darker than both flanks rejects that pattern.

A separate issue appeared when adding a margin against shore contamination. Small white patches on the terrain hillshade can occur on bright slopes. Treating every one as water before adding the margin left 11/17 of the new short samples on eligible land. Limiting the water mask to larger connected white patches restored 17/17. This margin issue occurred during development. It does not explain the original miss. [Fixed-location tests](../../data/sill/ablation.csv).

## What changed and how far it transfers

The detector now follows visible segments in the 2023 aerials, tests 6 m of edge at a time at any orientation and ranks candidates in a 66 m circle. Older aerials are a separate persistence check. They may predate excavation or have insufficient resolution. The former test already allowed contrast reversal between dates, but required the same centre samples to qualify in all three photographs.

I compared the leading five separated results with hand-read reference features, then moved each reference on a 4 m grid over nearby eligible land. A match requires a centre within 4 m and a direction within 25° where a direction is known. The old method gets credit for even its subthreshold results. Shifts overlap. These counts give a local baseline, with no probability of archaeological origin attached.

| Reference | Earlier rank | Revised rank | Earlier shifted matches | Revised shifted matches |
|---|---:|---:|---:|---:|
| Cap de Forma scarp | Miss | 2 | 7/366 | 2/366 |
| Pop Mosquer entrance area | Miss | 1 | 0/387 | 5/387 |
| Cala Morell house sides | Miss | 1 and 2 | 29/345 | 9/345 |
| Sa Ferradura municipal point | Miss | Miss | 0/421 | 16/421 |

[All placements and sensitivities](../../data/sill/sensitivity.csv) · [Geometric misses](../../data/sill/failure.csv) · [Approximate references](../../data/sill/references.csv)

**Independent location sources matter.** At Sa Ferradura the [Manacor municipal inventory, JA-128](https://plageneral.manacor.org/arxius/2022/02/cataleg/14_Volum_13_Jaciments_arqueologics_III_-_SEFYCU_2798244.pdf#page=71) and the [excavation team’s site description](https://museudemanacor.com/en/investigation/ongoing-projects/projecte-entreilles) give UTM numbers 33.2 m apart when read on the same modern grid. The museum does not specify the datum. Its point falls 2.9 m from the first result, with 10/381 shifted matches at the five-result limit. Its Cala Morell point falls 2.3 m from the first result, with 8/478 shifted matches. These point comparisons were made after inspection. The first Sa Ferradura edge might be an excavation boundary. The [field report, p. 52](https://museudemanacor.com/sites/default/files/2018-03/5-ilovepdf-compressed.pdf#page=11) describes a defended ascent and several structures. A site point cannot identify an individual wall. Both settlements have [published radiocarbon work](https://doi.org/10.1017/RDC.2017.51).

**Could the selector find Cala Morell?** The old 380 m spacing eliminated the relevant promontory in favour of a neighbour. I reran all 9,851 qualifying Menorcan chords, using a 132 m separation and centring each search one third of the way toward the tip. The selector receives no archaeological coordinates. Of 69 circles, 67 returned eligible lines. There were 4,338 usable proposals from 11,059 near the heads, compared with 11,657 of 13,616 in shifted inland circles. [The revised list](../../data/sill/dense_lines.csv) puts the western scarp and the Pop Mosquer trace first locally. At Cala Morell, D030's two highest scores tie on the visible house sides. The same three settings informed the design. This is a retrospective improvement in finding places to inspect. It is not a blind accuracy estimate.

## Additional coastline

I searched **192 distinct new square centres** across Mallorca, Ibiza and Formentera, covering 28.42 km² after removing overlap between the 400 m squares. The squares include sea, marinas and developed coast. The original 55 Menorcan squares and the two comparison settings are separate.

A diagnostic on Mallorca caught another error. Closing one long fragment by connecting its endpoints reversed the inferred seaward side. All 44 affected centres fell on a blank part of the terrain hillshade. The corrected method orders the four open mainland fragments around the island and checks each gap. It adds 50 centres, including two still on blank terrain. I retained all mistaken selections as comparisons. The first and corrected Mallorca passes yielded 35,807 and 37,077 qualifying chords, with 92 and 98 retained, respectively. Of the latter, 48 centres were already present. The Ibiza and Formentera pass kept 51 of 18,650. [Search sets](../../data/sill/counts.csv) · [Every square](../../data/sill/heads.csv).

| New-square search | Proposed | Usable | Retained | Squares with results |
|---|---:|---:|---:|---:|
| Land near centre | 39,488 | 14,650 | 1,726 | 183/192 |
| Land shifted inland | 46,154 | 35,814 | 1,582 | 163/192 |
| Water near centre | 51,439 | 2,660 | 918 | 152/192 |
| Water shifted seaward | 38,401 | 4,338 | 971 | 139/192 |

High contrast alone is cheap. In 52 new squares the best land score reached the ceiling. For the 51 Ibiza and Formentera squares I checked up to five selected edges per circle in 2002 and 1956–57 as well as 2023. Each date needed a consistent step at 12/17 positions, with up to 1.5 m normal alignment allowance in earlier photos. The supporting positions can differ between years. The old photos may show a different shoreline.

| Three-photo support | Fixed lines | Parallels shifted ±12 m |
|---|---:|---:|
| Land near centre | 150/250 | 66/331 eligible of 500 |
| Land farther inland | 163/250 | 105/459 eligible of 500 |
| Water near centre | 39/134 | 10/110 eligible of 268 |
| Water farther out | 25/167 | 6/188 eligible of 334 |

The 39 marine repeats span 19 squares. I reviewed their 2023 crops and intersected seven stations per line with [Spain’s marine maps](https://www.miteco.gob.es/es/costas/temas/proteccion-costa/ecocartografias/ecocartografia-baleares.html). The most frequent labels were rock outcrop for 15, vegetated compact bottom for seven, breakwaters for five, sediment for five and unmapped for seven. Fourteen centres are within 5 m of a mapped 1 or 2 m depth contour. The vegetation, gaps in coverage and presence of boats prevent a construction inference. [Historical scores](../../data/sill/repeat.csv) · [Seabed labels](../../data/sill/bottom.csv).

![Two large visual patterns and two detector examples at Caló des Màrmols, Canal d’en Martí, Punta Negra and Platges de Comte](../../figures/sill/cases.jpg)

### Follow-ups · qualitative lead / unvalidated

* **A073, Caló des Màrmols — dead-end for a fixed zigzag.** The broad angular band changes position and branching between aerials. I checked seven series from 1956–57 to 2023. The initial selection was a cove on the reversed arc.
* **B018, Canal d’en Martí — natural explanation favoured.** A [local account](https://guisatdeclick.ibiza5sentidos.es/2012/10/30/aquel-lugar-conocido-como-el-puerto-fenicio/) records a local tradition of a Phoenician harbour. The [Balearic geological survey, p. 4](https://intranet.caib.es/geoturfront/fichero/download/893/LIG%20Canal%20d%27en%20Mart%C3%AD%20EN.pdf#page=4) photographs a straight flooded channel here and explains how softer material within igneous dykes erodes. Its locality coordinate is 46 m from the search centre. The aerial alone cannot distinguish later modification of the rock. Neither explanation supplies a pre-1200 BCE date.
* **C039, Punta Negra — existing human activity.** The top land edge scored at least 13 of 17 in each of the three main products. A [local walking account](https://es.arabalears.cat/deportes/marina-sa-vallet-extremo-sur-seco-mallorca_130_5829151.html) places cart tracks, a quarry and three named boat shelters on this narrow point. The line cannot securely be assigned to one structure or period.
* **B040, Platges de Comte — inconclusive.** The two leading marine edges repeat across three photographs. Seven of seven points on the first and six of seven on the second intersect mapped rock. The surrounding network continues across a broad shelf. No diagnostic feature ties it to a settlement.

None of the new squares yielded evidence linking a previously unreported human structure to a securely dated pre-collapse context. Persistence back to 1956 cannot bridge that gap.
