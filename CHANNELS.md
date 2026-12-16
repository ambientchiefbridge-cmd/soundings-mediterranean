# Was H12 filmed? Do any new seabed ridges run to shore?

[Follow-up with Cap Estel dive footage, four survey days at Cabuel and the new Corsica search](ARCS.md)

[Watch the nearest named-beach lead](https://www.youtube.com/watch?v=k4AljeWPpes&t=26s) · [Inspect the measurements](data/channels) · [Reproduce the analysis](src/channels) · [Giens and the bowl](TRACES.md)

**No footage located at H12 and no new site securely dated before about 1200 BCE.** The clearest new terrain observation is a ridge off Pointe de Cabuel. Original survey points resolve its middle section. The raised profile disappears near shore, and divers had described a rocky shelf in this area by 1980. A real ridge alone says little about who, if anyone, made it.

## Where to look in the Giens footage

H12 is our name for a sand patch selected by depth and habitat on the western side of the Giens tombolo. It is one of several possible settings for a prehistoric bowl. Its representative point is **not an archaeological fix**. The [original investigation and position tests](TRACES.md) explain why the bowl could have come from elsewhere and why one vessel would not identify a settlement.

A useful way to check a local dive log is to ask which numbered beach marker the diver started from. Reading the graticule on [Van Van Than’s 2015 thesis, fig. 5-9B, p. 274](https://lacroix.univ-tln.fr/Theses_files/these-Than.pdf#page=274) puts H12 between the northings of **B23 and B24**. The approximate straight-line distances from H12 to the two plotted symbols are 180 and 206 m. They are distances to marks on a printed plan, distinct from distance offshore. The rendering, symbol sizes and shoreline changes limit precision. [Digitized readings](data/channels/markers.csv)

| Footage sampled | What can be seen | Location check |
|---|---|---|
| [Rencontre magnifique à l’Almanarre, Hyères, 0:26](https://www.youtube.com/watch?v=k4AljeWPpes&t=26s) · [1:00](https://www.youtube.com/watch?v=k4AljeWPpes&t=60s) · [1:36](https://www.youtube.com/watch?v=k4AljeWPpes&t=96s) | Rippled sand and a few strands on the bottom | Best beach-name match. No track, paired shore bearings or continuous route tied to the two markers in the material checked. |
| [Les Gobies, Giens, 7:49](https://www.youtube.com/watch?v=er2pBcZ7ff8&t=469s) · [15:37](https://www.youtube.com/watch?v=er2pBcZ7ff8&t=937s) · [23:25](https://www.youtube.com/watch?v=er2pBcZ7ff8&t=1405s) | Rock, then sand and vegetation, then a rocky shore | Different settings in the edit. The name Giens covers several coasts. |
| [Michel Augias, western tombolo documentary](https://cilpourladefensedumontdesoiseaux.fr/le-tombolo-ouest-un-chef-doeuvre-en-peril/) · [underwater sequence at 22:55](https://cilpourladefensedumontdesoiseaux.fr/wp-content/uploads/2023/11/Le-double-tombolo-de-Giens-a-Hyeres-Un-chef-doeuvre-en-peril-Partie-1.mp4#t=1375) | Grass at 22:37, a sand edge at 22:55, an urchin at 23:13 | The insert credits Seaquarium Institut Marin. The map earlier in the film cannot locate this cutaway. The [institute’s separate film at 1:26](https://www.youtube.com/watch?v=QPBKzyErtrg&t=86s) also lacks a usable fix. |

These are sampled scenes. Locality names and similar seabed textures cannot register a moving camera. A dive log, camera track with timing, or an uncut sequence with known landmarks could change that. The [French heritage catalogue](https://pop.culture.gouv.fr/recherche?q=Almanarre) returned 20 Almanarre notices, including 10 Mémoire notices at the time checked. None of the titles identified a bottom view at this patch. This leaves unindexed and unpublished material open.

### An underwater photograph came closer

I compared [77 OFB stations, 92 iNaturalist records with photos and 73 GBIF records with images](data/channels/collections.csv). The collections overlap. The closest biological record is honeysuckle with 54.6 km positional uncertainty. It illustrates the problem with sorting solely by distance.

* A [17 August 2024 fish photograph](https://www.inaturalist.org/observations/237110969) plots **100.6 m** from H12 with **36 m** reported uncertainty. [GBIF](https://www.gbif.org/occurrence/4936433308) republishes that observation. The image looks towards the surface and shows no seabed.
* OFB station FR9301613_949 records sand 67.2 m from the H12 representative point on 20 May 2010. The observer used a viewing scope. The closest station explicitly labelled as a diver transect in that query is 1,219.5 m away. Distances are to the point, not the patch boundary. [Nearby records](data/channels/nearest.csv)

The archival priority remains the original declaration or field sketch with a coordinate reference and the record of any residue analysis. Comparing that evidence to **all** plausible patches would protect against choosing H12 simply because it was the first lead.

## A new search for raised ground with a route to land

The excavated [Neolithic settlement of Soline on Korčula](https://hrcak.srce.hr/en/clanak/419724) provided a reason to test a different shape. A broad raised surface and a narrow land connection might remain visible even when individual walls are too small to resolve. This is an exploratory analogy. The detector has no measured success rate on submerged settlements.

I screened 308 one-metre terrain tiles from 16 [Shom and IGN packages](data/channels/new/packages.csv). The closest tile is just over 3 km from the prior search footprints indexed by this project. The older ridge search provides a baseline, while the new search measures relief in 24 directions around each possible centre.

| New area | Tiles with shallow data / read | Shallow coverage, km² | Ridge fits | Raised patches | With a narrow extension | Project toward dry ground |
|---|---:|---:|---:|---:|---:|---:|
| Canet-en-Roussillon coast | 23 / 48 | 9.157 | 0 | 103 | 6 | 0 |
| Étang de Berre including Vaïne | 56 / 85 | 29.042 | 569 | 34 | 3 | 0 |
| Eastern Var | 40 / 95 | 7.850 | 656 | 223 | 51 | 3 |
| Riviera | 49 / 80 | 6.994 | 355 | 153 | 31 | 2 |
| **Total** | **168 / 308** | **53.043** | **1,580** | **513** | **91** | **5** |

Coverage counts grid nodes from −15 to −2.6 m IGN69 at one square metre each. It is a common comparison band. The raised-patch test uses a different, shallower centre range. Across **4,206,264** valid centre and radius combinations, 513 patches survived local suppression. Of the 91 with promising narrow extensions, 89 still had a direction after checking adjacent tiles and gaps. For 88 there was a complete test to land or the distance limit. Five projected lines approached mapped dry terrain within the search window. Reaching land geometrically does not require a continuous ridge.

[Grid inventory](data/channels/new/grids.csv) · [Ridge pairs](data/channels/new/pairs.csv) · [Patch fits](data/channels/new/platforms.csv) · [Directions](data/channels/new/directions.csv) · [Shore tests](data/channels/new/links.csv)

![Five relief maps and a graph showing the raised middle of profile B and its disappearance near shore](figures/channels/profiles.png)

### What survived in the source points?

At four-metre intervals I compared the median height on each line with the higher of two flanks seven metres to either side. The original survey points supported 81 of 92 comparisons. Only 28 rose more than 12 cm above both flanks. The point clouds and terrain grids come from the **same survey**. This checks the effects of smoothing and interpolation, without an independent second date.

| Test | Centre elevation IGN69 | Rim to projected land | Sections raised / usable | Habitat or limitation | IGN views |
|---|---:|---:|---:|---|---|
| A · Cap Nègre | −2.47 m | 103 m | 7 / 24 | 99% of test disk mapped as seagrass | [1950–65](figures/channels/A-1950-1965.png) · [2000–05](figures/channels/A-2000-2005.jpg) |
| B · Pointe de Cabuel, Èze | −7.03 m | 48 m | 6 / 10 | 90% seagrass on disk, 91% rocky reef along first 40 m | [1950–65](figures/channels/B-1950-1965.png) · [2000–05](figures/channels/B-2000-2005.jpg) |
| C · Roquebrune-Cap-Martin sector | −7.66 m | 72 m | 4 / 10 | No polygon overlap in the queried layer. Seven sections lack sufficient returns | [1950–65](figures/channels/C-1950-1965.png) · [2000–05](figures/channels/C-2000-2005.jpg) |
| D · Le Lavandou | −5.31 m | 87 m | 6 / 18 | More than 99% of disk mapped as seagrass | [1950–65](figures/channels/D-1950-1965.png) · [2000–05](figures/channels/D-2000-2005.jpg) |
| E · Cap Nègre | −2.31 m | 86 m | 5 / 19 | 94% seagrass. About 119 m from A | [1950–65](figures/channels/E-1950-1965.png) · [2000–05](figures/channels/E-2000-2005.jpg) |

[Profiles](data/channels/new/follow.csv) · [All cross-sections](data/channels/new/cross_sections.csv) · [Habitat intersections including validation status](data/channels/new/habitat.csv) · [Observation stations](data/channels/new/stations.csv)

### Cabuel stands out locally, then loses its archaeological case

The middle section at B reaches 0.735 m above the higher flank. At 36, 40 and 44 m from the rim the differences fall to +0.010, +0.005 and −0.105 m. I shifted the first 40 m of each line sideways to check how often nearby seabed produced a similar result. At B, **six of nine** usable cross-sections on the nominated line exceeded 0.12 m. None of **107** usable sections on 16 neighbouring lines did. Only four neighbouring lines had at least eight usable sections. Unequal coverage, overlapping samples and choosing the best direction first preclude a significance claim. [All offsets, including failed coverage](data/channels/new/offsets.csv)

An older field study supplies an independent reason to expect this terrain. In [Weinberg 1980, p. 77, fig. 6 and §6](https://repository.naturalis.nl/pub/504050/BD1980050001004.pdf#page=5), divers describe a *Posidonia* shelf at 5–15 m with steep limestone edges off Cabuel. The printed locality is roughly 170 m from B if read as modern geographic coordinates. The broad study symbol cannot pinpoint the line. The [CARTHAM survey](https://www.amp.milieumarinfrance.fr/upload/iedit/10/pj/4716_15579_CARTHAM_LOT16_FR9301996_CAP_FERRAT_Final.pdf) and [local freediving account](https://www.lechasseursousmarin.com/zones/pointe-de-cabuel-cap-destel/) also fit a rocky headland. OFB’s closest station to B’s centre is 53.7 m away. Some habitat boundaries draw on bathymetry and imagery and lack field validation. A natural spur remains a good explanation.

### Other possible traps in the imagery

The [Vaïne line](figures/channels/north-current.jpg) scores 19 of 19 on the first 40 m, yet the nearest mapped dry ground is 213 m away. The [wider view](figures/channels/lagoon-current.jpg) and the 2000–05 layer show a long, regular alignment. A [regional inquiry](https://www.bouches-du-rhone.gouv.fr/content/download/27925/166467/file/Rapport%20d%27enqu%C3%AAte%20final%20avec%20surlignage.pdf#page=64) gives reason to consider modern utility crossings. I could not match a particular installation. Near [Canet](figures/channels/beach-current.jpg), long bands roughly follow the beach. None of the six initial extensions there passed the shore test.

The [aerial ledger](data/channels/photos.csv) records 65 image responses for 17 frames at 15 distinct centres, including different scales and historical mosaics. Glare, waves and dark water limit comparisons. The 13 bundled IGN views are credited in the [notice](NOTICE.md). A layer’s date range describes the mosaic, and the displayed pixel size does not establish that objects of that size are visible underwater.

**Decision.** No profile establishes construction, a secure pre-collapse date or archaeological novelty. A fresh computer detection can rediscover a well-described natural feature. To promote a lead I would look for an independently located view of repeated construction details, a dated deposit tied to that construction, and a check against the archaeological record. A percentage for the combined claim would be misleading without those observations and a calibrated error rate.
