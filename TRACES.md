# Where could the Giens bowl have rested?

[Follow-up on H12 with local videos, dive records and beach markers](CHANNELS.md)

[Open the map](data/traces/giens.geojson) · [Examine the measurements](data/traces) · [Reproduce the tests](src/traces) · [Earlier regional survey](BANKS.md)

**The position of the 1996 find remains unresolved.** The lead worth checking against the archive is H12, a patch of sand beside seagrass. A hydrographic survey measured roughly the reported depth there before the bowl was recovered. No artefact, habitation layer or building has been tied to H12. The older survey makes this a useful reference for comparing plans. It cannot identify the finder’s route.

![Terrain and habitat matches, with three possible coordinate systems for the coring transect](figures/traces/giens.png)

## What the finder could relocate

The critical evidence is on **printed p. 60** of [Long and Vella, DRASSM 1997, pp. 60–63, figs. 36–38](https://www.culture.gouv.fr/mc/content/download/264380/file/BS_Drassm_1997c.pdf?inLanguage=fre-FR&version=2#page=58). J. Warin recovered the vessel while freediving on the west side of the tombolo, in a sandy hollow about five metres deep among alternating sand and *Posidonia*. He and his son helped the subsequent investigation. The report explicitly describes his difficulty relocating the spot a year later. Divers marked and tested several similar places. They found compact mud and shells. The map’s stars mark sandstone samples. Figure 37 lists geological cores.

The partially preserved handmade bowl is about 25 cm across. The report notes charcoal on the exterior, concretions and erosion. The proposed dates changed from roughly 3500–2500 BCE to 2500–1800 BCE in [Long’s 2004 synthesis, §4, pp. 52–53](https://portcros-parcnational.fr/sites/port_cros/files/451a24bba562124d08858ebdf5455523.pdf#page=6). Both estimates rely on form. I found no direct radiocarbon result for the pot or residue. The ages attributed to Ly-8518 and Ly-8519 concern lagoon deposits. [Vella et al., figs. 4–5](https://www.ancientportsantiques.com/wp-content/uploads/Documents/PLACES/France/Camargue/FosLauronsOlbia-Vella2000.pdf#page=7) discuss the changing barrier and reworked shells. A vessel can be lost away from a habitation. Even a confirmed date for its use would leave that question open.

### Why a single pin would mislead

Reading the printed coordinates as degrees and decimal minutes gives the following nearest distances to a survey-era shoreline proxy, rounded to metres. Negative values place the core inland. The proxy is the first five-cell-median elevation of at least −0.3 m IGN69 encountered from the west. It differs from the beach seen by the team in 1997.

| Core | Distance in the text | If WGS 84 | If ED50 | If NTF, Greenwich |
|---|---:|---:|---:|---:|
| Tombolo | 75 | −56 | 51 | −16 |
| Tholos | ~130 | 121 | 229 | 160 |
| Clovis | ~300 | 45 | 159 | 82 |

Under ED50 all three points are offshore. The plotted order from land to sea is Tombolo, Clovis, Tholos, also the order drawn in the section. The prose puts Tholos before Clovis. Even exchanging the last two distances leaves discrepancies of tens of metres. The figure gives no secure datum. I kept [all nine interpretations](data/traces/cores.csv) and used a 700 m long corridor around the group. The corridor is a search choice. The report supplies no error radius or guarantee that the bowl was inside it.

## What singles out H12

I combined the [Shom and IGN laser survey](https://diffusion.shom.fr/donnees/altimetrie-littorale/litto3d-paca-2015.html) and [OFB habitat inventory](https://www.data.gouv.fr/datasets/habitats-marins-du-site-natura-2000-fr9301613-rade-dhyeres-etat-2006-2012-polygone). The baseline requires mapped sand within 25 m of living seagrass, a median elevation from −5.5 to −4.5 m IGN69 and at least 15 cm of rise at both ends of four of eight diameters, each 40 m long. Patches have at least 20 connected one-metre nodes. These are reproducible proxies for a verbal description.

* [27 patches](data/traces/hollows.csv) qualify along the 700 m section, with another 46 over the adjoining 2.3 km. Some may be fragments of the same feature. Using only fine sand leaves 18 in the section. Widening the depth tolerance to 75 cm gives 34 with all sand types. [All sensitivity runs](data/traces/sensitivity.csv).
* I read the actual [1896, 1969 and 1990–92 sounding files](data/traces/surveys.csv). They contain 48, 28 and 86 measurements in a 700 m square over the transect. This square and the coast-following search strip differ. Fourteen measurements in the strip met the nominal 4.5–5.5 m depth filter.
* H12 covers 94 nodes. Its representative node is **955134 E, 6223016 N in Lambert-93**. It was selected by proximity to the patch centroid before comparison with soundings. A 4.6 m sounding from S199105500 is [1.94 m away](data/traces/nearest.csv) and [1.15 m from the nearest qualifying node](data/traces/edge.csv). These are separations of recorded coordinates. The historical horizontal error could be larger.
* Seven [2007 SHOALS returns](data/traces/returns.csv) within four metres of that sounding range from −5.03 to −4.92 m IGN69. The sounding is relative to lowest astronomical tide. No depth change can be inferred from the unconverted numbers. The laser measurements underlie the grid. Only the earlier hydrographic survey supplies the independent depth check.
* I shifted all three historical sets together along the shore in one-metre increments, preserving offshore offsets and wrapping at the ends. [13 of 699 nonzero shifts](data/traces/shift.csv) put at least one qualifying sounding as close to **any** of the 27 representatives. This exploratory comparison tests spatial agreement between surveys. The shifts overlap, the depths influenced selection and no locations of known finds enter this test. **It supplies no probability that H12 is archaeological.**

The following [IGN mosaics](data/traces/aerial.csv) cover the same 210 m square centred on H12. Glare, variable contrast and vegetation limit comparisons. In the 2016–20 view a pale opening in darker cover is visible near the centre. I could not trace a building outline across the photographs.

| 2000–05 | 2016–20 | Current layer |
|---|---|---|
| ![H12 area, 2000–05](figures/traces/core-2000-2005.jpg) | ![H12 area, 2016–20](figures/traces/core-2016-2020.jpg) | ![H12 area, latest mosaic](figures/traces/core-current.jpg) |

## Searching the sheltered side and the bank

![Measured gaps between ridges at Giens and western Var](figures/traces/ridges.png)

The [extended crest search](data/traces/crests.csv) includes shallower ground, down to 0.6 m below the height reference, and runs out to 600 m from the shore proxy. Of 38 fitted ridges, [31 lie entirely within mapped living seagrass](data/traces/habitats.csv). Maps cannot exclude buried material beneath it. The closest segment to H12 is G030 at 40.09 m. The only right-angle pair, G002 and G012, is more than 400 m away. Both fall within seagrass. Their [fitted ends are 6.56 m apart](data/traces/junctions.csv).

G017 deserves a separate note. This 15.1 m ridge lies in mapped sand, 188 m from H12. Four source points on its axis have a median elevation 0.62 m above the higher of two flanking bands, each also containing four points. There is no matching return wall. The [source measurements](data/traces/source.csv) support local relief with sparse sampling. The mapped habitat, sand movement, vegetation and rock all need field checking. In another part of the tombolo a [geotechnical dive survey, pp. 184–194](https://lacroix.univ-tln.fr/Almanarre_files/ERAMM101.pdf#page=184) mapped a natural sandstone scarp with a breach, exposed clay and sand. Its sketch is local to route marker 9. I did not transfer its position to H12.

A second search required four raised sides simultaneously. It tested rectangles from 12 × 12 to 24 × 24 m. For each side it compared the mean height with parallel bands four metres inside and outside. The score is the weakest of the four rises.

| Area | Centres tested | Best weakest side | Centres reaching 15 cm |
|---|---:|---:|---:|
| Coring section | 32,832 | 12.76 cm | 0 |
| Remaining coast | 97,377 | 12.11 cm | 0 |
| Within 100 m of H12, finer repeat | 30,932 | 10.48 cm | 0 |

The [fine repeat](data/traces/fine.csv) uses one-metre spacing and 108 combinations of size and angle per centre. It overlaps the [coarser search](data/traces/boxes.csv). To check its limitations I added idealized rectangular banks to **copies** of the measured terrain and tested the coarser detector. At 60 cm high, only 9 of 400 one-metre-wide examples passed, compared with 289 of 400 three-metre-wide examples. At three metres wide and one metre high, 377 of 400 passed. [Sensitivity experiment](data/traces/recovery.csv). Those ideal shapes are easier to detect than many ruins. Buried deposits, posts, incomplete or narrow walls and small huts could easily escape these tests.

## New areas beyond earlier coverage

The [244 new kilometre tiles](data/traces/new/cells.csv) lie at least 1.89 km outside the earlier project footprints. Only 106 contain samples in the −15 to −2.6 m screening band. The area below counts those one-metre samples. The earlier mainland study also happened to retain 244 squares. This is a separate set.

| Coast | Tiles with shallow data | Shallow area | Ridge fits | Pairs |
|---|---:|---:|---:|---:|
| Côte Bleue | 14 | 1.39 km² | 106 | 1 |
| Western Var | 64 | 13.18 km² | 1,688 | 33 |
| Estérel sector | 28 | 3.60 km² | 341 | 4 |
| **Total** | **106** | **18.17 km²** | **2,135** | **38** |

Of [38 pairs](data/traces/new/pairs.csv), 37 are roughly parallel. The one corner, in western Var, is 85.39° with 4.75 m between the fitted ends. The lines lie around 14 m below IGN69. A date would require independent evidence for the local palaeoshore and human activity. In the [Côte Bleue photograph](figures/traces/east-current.jpg), parallel bands continue across a rocky margin. The [1950–65 inlet view](figures/traces/inlet-1950-1965.png) also shows the shallow headland visible in newer relief. At [the Var ledge](figures/traces/ledge-current.jpg), two crests rise 0.98 and 0.51 m above their higher flanks in the source points. They border a larger patchwork of dark and light cover. Regional [Reppe habitat investigations](https://www.paca.developpement-durable.gouv.fr/IMG/pdf/dossier_csrpn_posidonies_reppe_sanarysurmer_2021.pdf) describe fragmented meadows, dead matte and sand in this coastal setting. That is a plausible competing explanation, without a site-specific identification.

## The remaining evidence gap

I found a [catalogue record for the 2003 volume](https://pmb.culture.fr/opac/index.php?id=6570&lvl=notice_display) containing Long and Vella’s longer account. I could not verify its full text. No public field plan or diver account I located resolves the recovery point. The [ministry’s description of DRASSM scientific archives, p. 35](https://www.culture.gouv.fr/content/download/190729/file/Repertoire-ressources-documentaires-MC-28082017-1.pdf#page=35) makes the declaration or its archival reference the most useful next record. The dive grid, original bearings, coring datum, inventory number and any dated residues would help test associations.

A genuinely new settlement older than roughly 1200 BCE requires separate support for human construction or occupation, its age in undisturbed context and its absence from prior records. **No candidate here supports a 95% discovery claim.** No source located establishes a funding interruption. All observations are from existing surveys. [Data credits and reuse](NOTICE.md).
