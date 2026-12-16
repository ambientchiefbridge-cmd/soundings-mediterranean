# Looking past the 10 m pixels

[Open the comparison viewer](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html) · [See modern maps for all 26 leads](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/imagery.html) · [Read the review table](data/finer-review.csv)

**The strongest new observation is a set of four marks in a 1950s photograph of La Fossa, Spain.** A local underwater survey later recorded that its team had run out of time to examine the whole area. Their finds do not identify these marks. No independent flight reproduced all four. There is no defensible basis for a 95% claim that this or any other lead is a previously undocumented ancient structure.

## A feature outside the original search outline

Open [C1 at Calp](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#C1). Switch **Mark 1956 lines** on and off. Compare the right-hand image with the 1940s, 1977, 1989–90, 2019 and 2024 layers.

While checking the water around [M453](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#M453), I noticed an oblique dark stroke and a smaller, roughly three-sided pattern nearer shore. The mean of their eight endpoints lies about 190 m northwest of the Sentinel centre. They are roughly 43, 21, 25 and 16 m long. Only the last three form the small open outline. No continuous connection to the longer stroke is clear. These are measurements of photographic marks.

### What survives a second look

I digitised the four segments on the Spanish national mosaic of the American Series B flight. The regional and national products show essentially the same photograph. Treat the agreement as one observation.

| Image product | Weakest of four segments at the original position | Best result within 8 m |
| --- | ---: | ---: |
| American Series A, 1940s | −10.76 | 1.79 |
| American Series B, 1956–57, IGN | 6.05 | 8.31 |
| Same Series B flight, ICV | 7.53 | 11.13 |
| Interministerial, 1977 series | −10.60 | −3.83 |
| Coastal colour, 1989–90 | −3.67 | −1.58 |
| ICV, 2022 | −9.07 | −1.90 |
| PNOA, 2024 | −11.03 | −1.12 |

Scores are differences in displayed eight-bit grey levels. Higher positive values mean a dark line relative to both sides. Absolute values depend on image processing, water visibility and contrast. The [full table](data/calp-lines.csv) contains 24 products. None of the 22 outside Series B surpassed 3 on all four segments at any common shift. A blank or opaque patch of water can also fail this test.

The comparison uses a 350 m square on a 0.25 m output grid. Several sources have coarser native detail, including the [0.5 m Series A](https://dadesobertes.gva.es/es/dataset/ortofoto-de-1945-de-la-comunitat-valenciana-pancromatica-y-de-50-cm-de-resolucion). For each segment, the [script](src/archive.py) smooths greyscale intensity with a Gaussian of 0.75 m standard deviation and samples about every metre, excluding endpoints. At each sample it subtracts the centre intensity from the darker of two flanks 5 m away. It takes the median along each segment, then the lowest of the four medians. It tests 197 whole-metre translations in an 8 m radius, holding the four lines together. There is no rotation or warping.

The threshold and geometry are exploratory choices made after looking at the photographs. In a [sensitivity check](data/calp-sensitivity.csv), widening the search radius to 15 m or the flanks to 7 m added no independent flight. At a 3 m flank distance even Series B failed. The result depends on scale. It is unsuitable as a statistical test of age or construction. Sand cover, wrack, seagrass margins, beach changes, rock and temporary equipment all remain plausible.

### A survey that ran out of time

After identifying the lines, I checked local Spanish-language archaeology reports. Roberto Ferrer Carrión described [the 2010 survey](https://www.marqalicante.com/contenido/int_arqueologicas/doc_134.pdf) and a [three-day 2011 continuation](https://www.marqalicante.com/contenido/int_arqueologicas/doc_216.pdf#page=7). The latter covered a 450 × 150 m strip, recorded a natural submerged rock bar known locally as *la Barra* and discussed a possible wreck already noted in 2002. The team found predominantly Roman-period pottery and explicitly described insufficient time to cover the full scatter.

I compared the printed zone 31 coordinates in the 2011 tables with the mean of the traced endpoints. The nearest tabulated find is about 220 m away if the coordinates use a modern ETRS89 grid and about 240 m under an ED50 interpretation. The table gives a zone without resolving the datum. Find points do not define the full dive tracks. The report establishes an incomplete search **in the bay**. It cannot establish that C1 escaped inspection, that the pottery relates to C1, or that the lines are unknown to local archaeologists. The most useful missing evidence would be the original dive tracks and a dated seabed profile across the marks.

## What the declassified satellite film changed

[CAST](https://corona.cast.uark.edu/) provides georeferenced CORONA imagery. Its collection is a subset of the declassified archive. I intersected 1,161 atlas points with a catalogue of 2,214 frame polygons, using a regional bounding-box filter first. **251 point records** intersected a footprint, including 112 image matches and only three of the 26 shortlisted matches. [Every intersection and miss](data/corona-coverage.csv) is recorded. Missing coverage here says nothing about other archives.

I examined all 87 intersections at 37 selected points, covering 35 source frames on 10 dates in 1965–70 in Cyprus, Greece, Israel, Lebanon and Tunisia. The sites include the three shortlist hits, candidate-rich coasts, known harbours and literature leads. Four windows were entirely zero and are logged without a picture. Some others contain almost no usable terrain. Overlapping windows and forward and aft cameras repeat the same scene. Original raster spacing varies from about 1.7 to 3.3 m along the two axes. Film position, glare and seabed visibility limit what can be inferred.

### Sdot Yam, Israel

[Compare M536](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#M536) with [the modern image](https://www.arcgis.com/apps/mapviewer/index.html?webmap=c03a526d94704bfb839445e80de95495&center=34.88256,32.476861&level=18) and [the Israel Electric Corporation's autumn 2013 depth survey, figure 22 on page 96](https://iecmedia.iec.co.il/media/bczot2xj/svivaty-iec-2012_2013-hebrew.pdf#page=96). On the chart, north points towards the right. Converting the atlas centre into the chart's old Israeli grid gives roughly 139,200 E and 1,209,240 N (EPSG:28193). A small shallow rise shows up just to the north, within a broader nearshore band. The chart is too coarse for individual masonry.

A conspicuous patch of white water or exposed material is visible in the film. Here are my approximate picks for independent checking. Pixel counts start at zero in the downloaded PNGs. Offsets use each TIFF's own transform and UTM 36N relative to the atlas centre, rounded to metres for reproducibility. Actual accuracy is substantially lower.

| Date | Frame | Column, row | East, north (m) |
| --- | --- | --- | --- |
| 1967-09-26 | 1101-2168A042 | 183, 141 | −99, +127 |
| 1967-09-26 | 1101-2168F035 | 166, 191 | −127, 0 |
| 1968-08-20 | 1104-2203A040 | 198, 150 | −64, +105 |
| 1970-06-08 | 1110-2300F016 | 185, 127 | −15, +100 |
| 1970-06-08 | 1110-2300F017 | 196, 135 | −8, +92 |

The two 1970 picks agree to about 11 m. The 1967 picks disagree by about 130 m. The cameras could capture different breaking waves or different features, and the film may be misregistered. A shoal is a plausible explanation for white water near the northern edge of the 240 m Sentinel fit. There is no basis for extending that observation to date the entire outline. A thin streak in the 1967 aft view also crosses [M137](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#M137) on the same frame. It is absent in the forward view.

### Cyprus and Lebanon

* At [M993](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#M993) three views reach beyond the 1963 aerial mosaic, all on 28 June 1967. The present-day coastal projection southwest of the fit is absent. Glint or very dark water obscures the offshore target. [M944](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#M944) has two dates but no convincing enclosure.
* At [Amathus](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#M522), even the [documented ancient harbour](https://www.ucy.ac.cy/marecyprium/case-studies/amathus-harbour/) is hard to follow in 1970. Its perimeter is evident in the 2014 DLS photograph. At [Kyrenia](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#R3092), the exposed harbour arm is easy to follow. Visibility above water overstates what can be found below it.
* At [Salamis north point](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#R3037.1), the 1970 image shows a broad diagonal tonal change, insufficient to identify rows of masonry. [Davies in 2016](https://doi.org/10.1111/1095-9270.12187) reported earlier local photographs and subsequent reburial. See [the earlier account](FIELDNOTES.md) for the interrupted work.
* At [Tyre](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#R3469.1), the offshore moles attributed to Poidebard remain inconclusive in cloud and wave texture. [Published multispectral bathymetry work at Tyre and Ras Ibn Hani](https://pure.ulster.ac.uk/ws/files/90709158/Satellite_derived_bathymetry_for_maritime_archaeology_FINAL_Version.pdf) is a stronger basis for testing depth. These single-band film crops supply historical context only. No depth retrieval was performed.

## A wider search in Spain

I also inspected four photographic series across ten new 500 m windows in Calp, Benissa and Xàbia, plus ten products at [A1](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#A1). The B, J and K windows extend along shore outside the original template centres. Some 1989–90 coastal mosaics clip the offshore area. White cutoffs should be ignored.

The [Les Bassetes view](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#B2) shows an offshore chain of marks before construction of the modern marina. [K2](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#K2) shows a later projecting arm. At [Xàbia](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#J1) a dark linear feature appeared especially clear in 2022 south of the canal. The nearby [Roman fish-processing complex](https://mupreva.org/web_mupreva_dedalo/publicaciones/69/fr?q=va) makes an ancient interpretation tempting. But [an EPSAR engineering document](https://contrataciondelestado.es/wps/wcm/connect/PLACE_es/Site/area/docAccCmpnt?DocumentIdParam=3b33d1fc-398a-40da-8ef1-237bf98f083a&cmpntname=GetDocumentsById&source=library&srv=cmpnt) records a modern outfall starting at the northern end of the beach near the canal. The exact route and incomplete recurrence prevent identification.

## Reproduce or challenge the results

* [The image log](data/archive.csv) contains 171 rows. The viewer serves 83 CORONA crops, 78 Spanish orthophotos and six Cyprus orthophotos. Four empty CORONA windows appear only in the log. Existing Sentinel composites are extra comparisons. No synthesis or generative sharpening was applied.
* [Modern visual checks](data/finer-review.csv) cover all 26 finalists. These are human readings of map and orthophoto views. The [external map guide](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/imagery.html) lists Esri point metadata separately from the visual source. Native imagery and the service's displayed scale can differ. No proprietary map pixels are bundled.
* Bounds are left, bottom, right, top in the indicated CRS. CORONA columns and rows specify the source window size. The zero-based upper-left offset and six affine coefficients allow a direct crop. Nonzero percentage measures raster coverage only. The viewer adjusts the aspect of angular grids and centres each frame approximately. It performs no fine co-registration.
* The [source terms](NOTICE.md#coastal-archive) travel with the images. Source services can change. The catalogue SHA-256 at capture was `cccc60cf9a8a324a6ed9a84117ca0f7e13a7286e5869cfe4d134962141698aed`.

With the [main dependencies](requirements.txt) installed, run from the repository root.

```sh
python src/archive.py
python src/archive_offline.py scratch/Soundings-Archive.html
```

The first command checks the image hashes, dimensions, catalogue counts, displayed files and both Calp tables. Add `--write` to rebuild the two tables. The following optional online checks require Shapely and Rasterio. The second reads selected parts of the TIFFs over HTTP.

```sh
python -m pip install shapely rasterio
python src/cover.py
python src/archive.py --replay M536_1110-2300F016.png M993_1042-2184A054.png
```

The archive can reject an interpretation or show that a shape was visible by a given year. Ancient construction requires evidence of human workmanship and independent dating. Novelty requires comparison with inventories and field records, including material that may be unpublished. No calibrated sample establishes a 95% probability for that combination here.
