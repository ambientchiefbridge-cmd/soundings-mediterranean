# A swimmer at Cala sa Figu and a 1905 drawing of Marceddì

**17 December 2026 · Sardinia** · [Location tests](figures/trail/locations.png) · [Measurement tables](data/trail) · [Reproduce](src/trail) · [Previous Capo Ferrato search](CAPE.md)

I found underwater images labelled Cala sa Figu and compared a surface view with the coastline. The closest fits fall well east of the three apparent circles. On the other side of Sardinia, a new 37-square search and a pair of early drawings point to different parts of a lagoon. One apparent match to the drawings is particularly deceptive.

**No new human-built feature can be dated before about 1200 BCE from these results.** An optical recurrence, a historical report and a positive identification each answer different questions. The evidence falls short of a 95% discovery claim.

![At Cala sa Figu the best skyline fits occur well away from C34. At Marceddì the reconstructed positions scatter near a line of three bright points.](figures/trail/locations.png)

## Can the swimmer see the three circles?

The original group, C34, lies near exposed rocks at Cala sa Figu, north of Capo Ferrato. [Italy’s culture ministry](https://idese.cultura.gov.it/place/cala-sa-figu/) cautions that maps can confuse the cove with nearby Portu de s’Ilixi. Even a perfectly labelled film may cut between bays.

I checked [27 video listings](data/trail/videos.csv) through public image previews. Twenty-six had sampled frame grids, one only a cover image. These are approximate times. I could inspect the samples and a larger surface still, without full-resolution playback or audio.

| Source | What the sampled images support |
| --- | --- |
| Roberto Frau, *Cala sa Figu 2019* · [0:50](https://www.youtube.com/watch?v=8WzOVsoU0BY&t=50s) · [1:12](https://www.youtube.com/watch?v=8WzOVsoU0BY&t=72s) · [2:12](https://www.youtube.com/watch?v=8WzOVsoU0BY&t=132s) | Birds on a pale outcrop, a wooded point and a distant skyline. Underwater, a gap among boulders, a thin line and straight splits in rock. I cannot trace a laid circular wall. |
| mauroibra · [snorkelling from 0:35](https://www.youtube.com/watch?v=9oWyIYLDVpo&t=35s) · [octopus](https://www.youtube.com/watch?v=BK3oXqiZlxA) | Rough rock and marine life. There is no usable survey position in those views. |
| Antonello Cugia · [0:23](https://www.youtube.com/watch?v=pzF4yNJLhTc&t=23s) | A rocky overhang at the surface, sand and boulders under water. The geometry is insufficient to identify the outcrop. |
| Simon Ska · [1:12](https://www.youtube.com/watch?v=SAIzqTboOYM&t=72s) | A brief underwater insert in an aerial tour of both coves. The cut to a divided beach makes continuity especially doubtful. |

### Matching the rock and the hills together

I marked 18 points on the skyline in [Frau’s surface preview](https://i.ytimg.com/vi/8WzOVsoU0BY/hq1.jpg). Using 1 m coastal lidar for nearby hills and Copernicus GLO-30 farther away, I predicted the visible skyline from 284 possible swimmer positions around nine rock groups. I tried two lens projections and two ranges of camera tilt. These assumptions matter because the actual camera calibration is unknown.

With the nearest rock required to appear in front of the camera, the best rectilinear fits were east of C34. The other projection favoured Portu de s’Ilixi. Then I checked the rock itself. The latter fit would place its left edge well outside the picture. I refitted all positions requiring both ends of the outcrop to lie within 30 pixels of the observed edges. The table gives the smallest skyline error in pixels, measured on a 480 × 360 preview. Smaller values indicate closer fits.

| Projection and tilt range | Best within 25 m of C34 | Best anywhere tested | Distance of best fit from C34 |
| --- | ---: | ---: | ---: |
| Rectilinear, narrow | 5.088 | 2.385 | 429.7 m |
| Rectilinear, wide | 3.260 | 2.385 | 429.7 m |
| Equidistant approximation, narrow | 5.926 | 3.631 | 442.0 m |
| Equidistant approximation, wide | 4.344 | 2.539 | 437.3 m |

The four best combined fits lie 25–38 m from another group in the earlier survey, C35. Three fits hit the 130° limit of the lens search. The coastline layer may merge rocks, a wave can hide an edge, and the skyline trace includes vegetation. These are substantial uncertainties. A match to one surface view cannot place the swimmer throughout an edited film. **No sampled sequence identifies C34.** [First fits](data/trail/viewpoints.csv) · [Rock edges](data/trail/span.csv) · [Combined fits](data/trail/joint.csv)

## The missing stone vessel

[Piero Bartoloni, printed p. 168](https://iris.uniss.it/retrieve/e1dc1a2d-0c57-1507-e053-3a05fe0ac7a3/Mastino_A_Da_Olb%C3%ACa_ad_Olbia.pdf#page=159) says he examined a tapering stone vessel with grooves near the rim, reportedly recovered in the late 1970s near Capo Ferrato. He considered it Mycenaean and did not know its subsequent whereabouts. He gives no surveyed findspot. [Alternative proceedings text](https://www.academia.edu/31150213/2004_Da_Olb%C3%ACa_ad_Olbia).

I checked the [national catalogue’s Muravera entries](https://catalogo.beniculturali.it/search/City/muravera) and selected stone records in Cagliari. [Record 2000202413](https://catalogo.beniculturali.it/detail/ArchaeologicalProperty/2000202413) is a centrally perforated implement. [2000202406](https://catalogo.beniculturali.it/detail/ArchaeologicalProperty/2000202406) concerns Antas. Neither matches the description. The catalogue search was partial. A find may be indexed by its place of storage or remain outside public inventories.

The [Cagliari archaeology office](https://sabapca.cultura.gov.it/archivi/palazzo-delle-seziate/) holds both territorial and scientific records. Its [historical inventory](https://sabapca.cultura.gov.it/wp-content/uploads/2026/04/Censimento-AS-SABAP-per-consultazione.pdf) lists Muravera files 493–496, covering land use, plans and Nuraghe Scalas. I found no vessel entry in those descriptions. An inquiry has gone to the office for the inventory, recovery or handover record, deposit and photograph, with a separate question about survey images of Cala sa Figu. The vessel’s location and its link to this particular bay remain unverified.

## A second coast and an unexpected source

A footnote following the Capo Ferrato reference in [*Mare Sardum*, p. 163, note 26](https://iris.uniss.it/retrieve/e1dc1a2d-087a-1507-e053-3a05fe0ac7a3/Mastino_A_Mare_Sardum.pdf#page=160) led west to Marceddì. It describes Edoardo Benetti’s 1905 report and a later relocation by Nicola Porcu. A [local archaeological assessment, p. 3](https://bussola.s3.eu-west-1.amazonaws.com/851159/Relazione-archeologica-e-classificazione-beni-architettonici.pdf#page=3) attributes deep carinated cups of the Middle Bronze Age to the vicinity. [Anna Ardu](https://www.academia.edu/29763106/I_PAESAGGI_COSTIERI_DELLA_SARDEGNA_OCCIDENTALE_DAL_CAPO_DELLA_FRASCA_ALLA_CALA_DI_SU_PALLOSU_DAL_X_AL_V_SEC_A_C) reports worked stones and Middle and Late Bronze Age material from subsequent underwater work east of Sa Tribuna. The [University of Cagliari](https://web.unica.it/unica/it/news_notizie_s1.page?contentId=NTZ38721) advertised a 2007 presentation by Carlo Lugliè and Ignazio Sanna on the lagoon investigations. The archaeological lead has a long history.

### The imagery result before seeing the drawings

I screened 37 new 400 m squares at the lagoon, 5.92 km² including land and untested edges. The primary pass tested 2,463,070 one-metre centres. A second pass excluded bright surfaces and repeated the search at 2,303,204 of them. Persistent signals included the pier, fishery enclosure and causeway. One embankment response, W32_1, passed in all 32 directions in both search and check images. [Regional history of the hydraulic works](https://www.sardegnaambiente.it/documenti/1_25_20070604092714.pdf#page=1) · [All squares](data/trail/screen.csv) · [First pass](data/trail/checks.csv) · [Restricted pass](data/trail/dimmer.csv)

A less obvious result, **W12_low2**, was a pale tip on an elongated shallow spur. At a 5 m filter scale, 31 of 32 directions agreed in 2006–08 and 2025. All 32 agreed in 2016 and 2019, and none of 38 nearby shifts matched that count. On a different measure, its central disc was brighter than the surrounding band in all [14 usable image layers](data/trail/tip.csv). In ten it beat all 48 nearby comparisons. Those overlapping comparisons, repeated flights and post-selection prevent a statistical discovery claim.

The earliest contrast is weak. A pale tip is visible in 1968 and 1977–78. By 1997 a broader oval with a dark surround appears. Changing visibility, shallow sediment, vegetation or engineering could explain the differences. The 1940s request was mostly blank.

**Open the regional views** · [1968](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3Aortofoto_1968&styles=&srs=EPSG%3A7791&bbox=456800%2C4396220%2C457360%2C4396780&format=image%2Fjpeg&width=1600&height=1600) · [1997](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3Aortofoto_1997_costa&styles=&srs=EPSG%3A7791&bbox=456800%2C4396220%2C457360%2C4396780&format=image%2Fjpeg&width=1600&height=1600) · [2006–08](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3Aortofoto_2006_2008_costa&styles=&srs=EPSG%3A7791&bbox=456800%2C4396220%2C457360%2C4396780&format=image%2Fjpeg&width=1600&height=1600) · [2025](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3AMosaico_ortofoto_2025&styles=&srs=EPSG%3A7791&bbox=456800%2C4396220%2C457360%2C4396780&format=image%2Fjpeg&width=1600&height=1600). The patch lies slightly left of centre and about two thirds down.

### The test with the drawings

Massimo Casagrande’s 2023 paper on a Roman villa reproduces [Benetti’s two sketches on p. 26, figures 29–30](https://www.fastionline.org/files/original/ddc27018134118651e6a75e98a38cb58eec87884.pdf#page=26). Figure 29 places a circle in the water, associates it with prehistoric ruins and includes a pot drawing. Figure 30 shows a similar mark at a different scale. This pottery belongs to the **west-coast account**, independent of Bartoloni’s missing stone vessel in the east. [Publisher](https://www.fastionline.org/s/folder/item/97207) · [Alternate text and captions](https://www.academia.edu/128413965/Massimo_Casagrande_2023_Lo_scavo_della_villa_romana_di_S_Angiarxia_San_Giorgio_a_Capo_Frasca_Arbus_OR_)

The captions cite **ASSACO, Faldone 850.1**. The public inventory also lists Benetti’s letters to Taramelli from 1903–1912 under **51.1**. I could not establish whether the identifiers refer to the same material.

I fitted both drawings to [the 1954–55 shoreline](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3Aortofoto_1954_1955&styles=&srs=EPSG%3A7791&bbox=454800%2C4393600%2C459600%2C4398400&format=image%2Fjpeg&width=2100&height=2100), testing two readings of the northern headland in each. All four full fits fall **169–241 m from W12_low2**. Landmark errors of 66–108 m are large. Omitting individual landmarks moves the estimates substantially. One two-point fit gets within 40 m of W12 but misses the omitted landmark by 268 m. [All 20 fits](data/trail/sketch.csv)

The first fit lands within eight metres of a bright spot in the [2006–08 inlet view](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3Aortofoto_2006_2008_costa&styles=&srs=EPSG%3A7791&bbox=456680%2C4396040%2C457160%2C4396520&format=image%2Fjpeg&width=1600&height=1600). This looks persuasive until the view widens. The spot is the middle of three aligned points, 98.69 and 99.87 m apart. The same arrangement is visible in [1968](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3Aortofoto_1968&styles=&srs=EPSG%3A7791&bbox=456680%2C4396040%2C457160%2C4396520&format=image%2Fjpeg&width=1600&height=1600) and [1997](https://webgis.regione.sardegna.it/geoserverraster/ows?service=WMS&version=1.1.1&request=GetMap&layers=raster%3Aortofoto_1997_costa&styles=&srs=EPSG%3A7791&bbox=456680%2C4396040%2C457160%2C4396520&format=image%2Fjpeg&width=1600&height=1600). Such regular spacing makes markers or other works plausible. I could not identify their function in the [regional infrastructure layers](data/trail/works.csv). The drawing is too imprecise to identify any one point. [Spacing measurements](data/trail/row.csv)

I repeated the search around the reconstructed positions, excluding the three points and map lettering. A second, offset image set recovered more of the area. Of 54,522 possible one-metre centres, 39,368 could be tested. **Seven patches and zero rings** survived the first three dates. A separate check centred directly on each aligned point found at most two of 32 directions supporting the same rim across those dates. Water clarity, sediment and the excluded areas leave room for buried or faint remains. [Search area](data/trail/area.csv) · [Patches](data/trail/inner.csv) · [Direct rim tests](data/trail/around.csv)

The most discriminating missing evidence is the original underwater survey plan or a position tied to the pottery and building stones. Matching it would test a historical identification. A claim of a new site would still require evidence of a distinct, previously undocumented structure and a secure date for that structure.
