# What was under the water?

**[Open the 12-case viewer](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html)** · [Survey grid](data/seabed/grid.csv) · [Source requests](data/seabed/imagery.csv) · [Code](src/seabed/)

Catalonia, western Mediterranean · 15 December 2026 · Desk study

**No previously unknown ancient site reached 95% confidence.** The most useful result was finding where different maps tell different parts of the story. At El Port de la Selva, a seabed map says seagrass and sand. A maritime planning layer puts the very same points well inside a 1993 artificial reef zone. Around Barcelona, the detector picked up two concrete platforms already shown in a diving guide. Neither is an archaeological discovery.

## The search

I selected new geography before fitting any features. The 104 non-overlapping 3 km squares span the Ebro delta to the northern Costa Brava. The nearest square is about 1.56 km from a prior search footprint in this project. This describes novelty relative to Soundings. The Catalan coast has been extensively studied by others.

| Stage | Actual scope | What it measured |
| --- | ---: | --- |
| Coastal elevation and relief | 104 squares, 936 km² gross | 540.51 km² returned valid elevation pixels. A rough submerged-interior mask admitted 436.88 km². |
| Geometric screen | 6,368 raw fits, 893 retained | 562 ridge segments and 331 compact objects in 77 squares. Segments can describe the same feature. |
| Separate aerial search | 97 areas, 500 m square each | 24.25 km² of 2025 photography on a 25 cm grid. About 15.92 km² met the optical water mask. The areas overlap the elevation search. |
| Optical corners | 3 strict and 79 relaxed | Two alternative settings on the same images. They overlap. Many hits are harbour edges, boats, floating gear, waves or fractured rock. |
| Targeted photographs | 150 requests around 41 centres | Selected 320 m frames in six product series from 1945–46 to 2025. Some show only surface texture, blank coverage or water. |
| Direct elevation checks | 147 readings across 21 profiles | Seven model values per profile. The [viewer](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html) presents 12 examples with 41 aerial extracts. |

The two discovery passes began from the geography and broad shallow-water proxies. The photographic search did not use the results of the ridge detector to choose its patches. Aerial photography and marine surveying supply the fine detail in this round. The earlier [archive investigation](ARCHIVE.md) describes the separate CORONA satellite work. The older Catalan series are aerial photographs.

## How the evidence changed the interpretation

### A gap in the records that was followed up

[El Port de la Selva, G710-05](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html#G710-05). Two of the detected compact rises, 63 m apart, belong to a larger cluster. The seabed classifications at G710-05 and G710-02 are Posidonia and sand respectively. Neither point fell inside the substrate inventory’s artificial categories.

A [regional fisheries contract, pp. 2–3](https://contractaciopublica.cat/portal-api/descarrega-document-antic/93089717/81b37e7c8ab07139df3569c17944d781#page=2) described a real problem with the archives. Officials lacked reliable present-day positions for some reef modules. A [park planning study, section 3.3.13](https://governobert.gencat.cat/web/shared/Transparencia/normativa-en-tramit/VPD/en-tramit/ordres/ordre-pla-rector-parc-natural-cap-creus/03-informacio-publica/07_20241022_memoria_justificativa_annex1_1_3_medi_socioeconomic.pdf#page=115) describes production reefs in the bays and protective modules around them. It dates completion here to 1992. The [fisheries register](https://agricultura.gencat.cat/ca/ambits/pesca/proteccio-recursos-litoral/esculls-artificials/llistat-ubicacio/index.html) and the spatial layer give 1993. The [department’s 2022 report, p. 360](https://agricultura.gencat.cat/web/.content/de_departament/de10_publicacions_dar/de10_09_departament/2022-memoria-departament.pdf#page=360) records a later side-scan sonar and remotely operated vehicle survey across government-owned reef areas, plus interviews with fishers. The earlier gap cannot establish that nobody looked.

The decisive check came from the Generalitat’s [maritime planning service](https://agricultura.gencat.cat/ca/serveis/cartografia-sig/serveis-web-geografics/). The centres are 40.2 and 101.6 m inside production zone PSA1. Its record lists 325 modules over 4.897 ha. The amber line in the viewer approximates the zone boundary to the nearest metre. The actual point tests used the service geometry. The reef is a strong modern explanation. Matching a specific module still requires the survey positions.

Across all 893 detections the [reef screen](data/seabed/reefs.csv) found 30 centres inside six mapped reef zones. Only two of those 30 also fell inside the substrate map’s human-made classes. **A single inventory would have missed 28 pieces of context.** A broad concession can include extensive unmodified seabed. For example, [G107-01](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html#G107-01) lies in a 3,323 ha zone. That alone barely constrains what caused one 80 m ridge.

### Controls that looked promising

* [Mar Bella, Barcelona](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html#G404-01). Two fitted centres sit 53 m apart. Their model elevations are −1.58 and −1.61 m, with samples 24 m to either side between about −7 and −9 m. [FECDAS, Route 3, p. 28](https://fecdas.cat/wp-content/uploads/2023/10/Itineraris-Platjes-de-Barcelona-Submarinisme-v10.pdf#page=28) independently maps two concrete platforms beyond this breakwater. The guide is a strong visual match. It supplies no survey-grade coordinates for the two tops.
* [Maresme, G415-C1](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html#G415-C1). The 4 m optical pass picked an underwater corner on sand. The nearest mapped artificial structure is just 1.4 m away in the data, close enough for positional uncertainty to matter. Compare the 1956–57 and 1983–89 beach spur with the submerged shape in 2025. This is the strongest historical explanation for a detection the point classification missed.
* [Begur](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html#G604-01). A 23.7 m fit stands 2.41 m above its two near flanks on average. A 290 m² mapped rock polygon encloses its centre. The habitat service also identifies shallow exposed rock. Both layers belong to one mapping programme. A regional artificial reef listing by itself would have been a much weaker association.
* [Torredembarra](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html#G201-15). A narrow line crosses a rock ridge. The centre lies within mapped artificial strip 17316, very close to its edge. The [municipal engineering annex, pp. 23–26](https://contractaciopublica.cat/portal-api/descarrega-document/302799451/6A3D85E4A97B3668038AA8BD100B9A86#page=26) describes nearby natural ridges and maps a shore-normal outfall. The separate local survey around the sculpture has limited coverage. I have no exact registration of that engineering drawing to the detected pixel.
* [Cambrils](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html#G104-01) and [Sant Antoni de Calonge](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html#G507-01). Aerial timelines or [local engineering history](https://www.3cat.cat/3catinfo/uns-espigons-submergits-evitaran-lerosio-de-la-platja-de-sant-antoni-de-calonge/noticia-amp/27435/) support the mapped erosion-control works. The latter was the highest ranked geometric fit.
* [Roses](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html#G704-01) and [Alfacs Bay](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html#G017-C1). Rings and grids coincide with the water-surface installations. [Local accounts](https://www.viladeroses.cat/roses-descobreix-des-del-mar-una-activitat-que-te-a-la-vista-la-cria-de-llobarros-i-orades/) and the park study describe fish cages by Roses. A [preventive archaeological report for a proposed farm, p. 3](https://calaix.gencat.cat/bitstream/handle/10687/441233/qmem14918.pdf?isAllowed=y&sequence=1#page=3) gives a different location. Its findings cannot be transferred to these rings.

### An unexplained line

[Open G701-01 in the Gulf of Roses](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/seabed.html#G701-01) and choose the 1.1 km view. A narrow stroke runs along the shore, breaks, then continues. The 144 m detector fit is only a piece of it. The centre reading of −6.60 m is 0.615 m above the mean at offsets of ±6 m. The substrate map gives sand, the reef query returned no zone and the optical views are inconclusive. A bedform, modern equipment and a line along a survey boundary remain plausible. No wall junctions, diagnostic material or age evidence emerged. This is a question about the model first.

I would check the original overlapping survey strips, independent acoustic backscatter and pre-existing cable or fisheries records before promoting this lead. Only an independent return at the same position can settle the survey-artifact question. Dating and prior reporting would remain separate questions. A search of accessible archaeological and local material did not yield an abandoned ancient-site investigation tied to this line. The [Catalan underwater archaeology centre](https://www.mac.cat/ca/Recerca/CASC) is the appropriate place for an authoritative inventory check. No private register was accessed and nobody was contacted.

## What each sensor can establish

The [ICGC elevation model](https://www.icgc.cat/ca/Geoinformacio-i-mapes/Dades-i-productes/Elevacions/Batimetria) combines airborne bathymetric lidar, multibeam and single-beam soundings, intertidal profiles, satellite depth estimates and interpolation. It includes rigid structures. The 1 m grid is a sampling interval. It cannot identify the instrument behind every pixel or guarantee metre-scale accuracy. The shaded relief and [profiles](data/seabed/profiles.csv) are views of the same model.

The [2021–24 marine habitat programme](https://mediambient.gencat.cat/ca/05_ambits_dactuacio/patrimoni_natural/sistemes_dinformacio/habitats/habitats-marins/projecte-mapa-dels-habitats-marins-de-catalunya/) used lidar in shallow areas. Its deeper work included side-scan sonar, multibeam, sediment profiling, sampling, dives and remotely operated vehicles. I queried the published [habitat and bottom classifications](https://agricultura.gencat.cat/ca/serveis/cartografia-sig/bases-cartografiques/habitats/habitats-marins/) at 34 locations. Raw side-scan records, video, seismic traces and new field observations were unavailable for these comparisons. The classifications and elevation data may share inputs.

[Territorial orthophotos](https://www.icgc.cat/ca/Geoinformacio-i-mapes/Dades-i-productes/Imatge/Ortofoto-Territorial) give separate photographic evidence. The current series provides 25 cm pixels. Requesting historical mosaics on the same grid cannot recover missing detail. The dates refer to product series. Marine visibility and georeferencing change between flights.

I assessed radar and gravity for this scale and excluded them from the measurements. [Spaceborne SAR bathymetry using wave shortening](https://link.springer.com/article/10.1007/s12567-018-0234-4) infers depth from sea-surface waves and needs suitable conditions. It cannot resolve these individual submerged structures through direct returns. [NASA's SWOT gravity example](https://science.nasa.gov/svs/surface-water-and-ocean-topography-swot-vertical-gravity-gradient/) approaches 8 km resolution. A 24 m target is about one three-hundredth of that length. Direct backscatter or sub-bottom profiles would be much better investments for the open questions.

The approach builds on [semi-automated feature extraction from bathymetric lidar](https://doi.org/10.1002/arp.1939). This experiment combines an independent corner search, flank-based ridge scoring, local controls, historical timelines and two different kinds of inventory checks. I make no priority claim for the algorithms. [Work in the Venice lagoon](https://doi.org/10.1002/arp.70004) shows what additional evidence electrical resistivity, multibeam and sediment profiling can provide in shallow and buried settings.

## Screening and checks

1. **Selection.** Eight 48 km overview maps at 32 m sampling ranked candidate squares using an empirical coastal colour range. Keep at least 320 valid overview pixels with display red 181–232, taking the largest count across overlapping maps. In ETRS89 / UTM 31N, exclude squares within 500 m of any earlier Sentinel search window, Iunca or archived image footprint. The rule applies to the fine search, not the regional planning maps. The [grid](data/seabed/grid.csv) records each projected centre, selection count and rounded minimum gap. This favours mapped coastal waters with shallow pixels.
2. **Relief.** Use the alpha mask and red channel 72–189 on the 1 m WMS colour rendering. Erode the valid region at red ≤191 with a 21-pixel square. Detect ≥17 m line segments in enhanced shaded relief. Retain raised sections against both flanks at 4, 8 or 12 m. A second detector uses local high-pass components and rotated bounding boxes. Sort by contrast, length or fill and surrounding roughness. Within a tile suppress hits closer than 45 m to a stronger retained hit and cap each family at 12. Pixel colour thresholds can drift if the display palette changes. No conversion of display colour into reported metres was used. [Signals](data/seabed/signals.csv) give fitted length and an angle clockwise from image right. The measure column is the flank offset for ridges and box width for compact fits. A score is a ranking heuristic.
3. **Photography.** Within each square, score 36 possible 500 m patches by apparent shallow area and proximity to a land or coverage edge. Keep the best over 0.05. On the 97 chosen frames use smoothed blue and green excess over red to mask water, erode, enhance local contrast, then fit lines. Require 12 of 13 sampled positions in the mask. The strict pass pairs near-perpendicular edges ≥8 m with endpoints within 5.25 m. The exploratory pass uses ≥4 m and a 3 m gap. Both require an absolute unit-vector dot product ≤0.225. Suppress neighbours within 37.5 m and retain at most four per image. [Pass counts](data/seabed/screens.csv) and [optical results](data/seabed/optical.csv) use S for strict and C for exploratory. Totals before suppression were 4 and 137 pairs.
4. **Profiles.** Each reported height comes from an ICGC GetFeatureInfo request. Offsets are perpendicular to the fitted image axis, calculated as (−sin θ, cos θ) times distance and rounded to a grid cell. For three optical hits the profile axis was chosen visually. Projected coordinates are in metres, image indices are zero-based from the upper left, and heights are orthometric. Decimal precision records the service response, with no implied survey accuracy. Seven samples cannot recover a detailed cross-section. Illustrative cases were selected after inspection.
5. **Inventory checks.** The [class 7 query](data/seabed/inventory.json) returned all 844 mapped polygons for human alteration in that layer. Of 893 points, 88 fall on engineered rock or concrete, 16 on deposits, 11 on dredged beds and 2 on other human-made objects. At a 5 m tolerance 130 are near or inside. A separate [dual-layer lookup](data/seabed/cover.csv) uses exact point containment on the geometries returned, since a bounding-box query alone produces spurious matches. The [maritime screen](data/seabed/reef-maps.csv) uses the 77 occupied squares at 5 m resolution with a one-cell margin, followed by GetFeatureInfo and geometric containment on 31 hits plus four supplemental queries. Small or unrendered zones can be missed. The two inventories overlap. The remaining centres have no automatic claim to human origin, antiquity or novelty.

### Did the detector learn anything about human activity?

For each retained point, sample up to 64 comparison cells 70–250 m away in the same square and mask with display red within three units. Each point gets equal weight. Of 893 detections, 880 had at least 16 controls. The 55,526 sampled comparisons can overlap. The detected centres landed in class 7 at **13.07%** (115 of 880) against **9.00%** for the average matched neighbourhood. The difference was **+4.07 percentage points**.

Resampling the 77 occupied squares with replacement 20,000 times gave an exploratory 95% percentile interval of +1.53 to +7.26 percentage points. Leaving out any one of eight overview regions kept the difference positive (+2.37 to +4.89 points). Adjacent squares can be correlated. The grid, matching rule and threshold choices affect the result. This is a test of enrichment for mapped human activity, including dredging. **It gives no probability that a particular object is ancient.** A detection probability for new archaeological sites would require dated positives, credible negatives, independent spatial evaluation, an appropriate base rate and an authoritative prior-work check. Searching more squares also creates more opportunities for accidental fits.

## Reproduction

Run from the repository root with the packages in [requirements.txt](requirements.txt). The first two checks are offline.

~~~sh
python src/seabed/replay.py
python src/seabed/uncertainty.py
python src/seabed/replay.py --overview
python src/seabed/design.py
python src/seabed/replay.py G404 G416
python src/seabed/replay.py --all
python src/seabed/replay.py --probes --covers
python src/seabed/reefs.py
python src/seabed/plates.py
python src/seabed/plates.py scratch/seabed --pack Soundings-Seabed.html
~~~

The online replay retrieves only the named inputs for each stage. Allow several hundred MB for the full scan. It stops on changed image bytes or changed assertions. WMS encoding can change even if the seabed has not. OpenCV builds can also produce small differences. Geographic matches use the provider's current geometry. The 470-entry [imagery manifest](data/seabed/imagery.csv) includes overviews, surrounding context and low-information requests. The [control results](data/seabed/controls.csv) and queries support numerical checks without downloading the full model. No large regional rasters are bundled. [Rights and credits](NOTICE.md) apply to all copies and derivatives.
