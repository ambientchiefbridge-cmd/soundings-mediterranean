# A dive at Cap Estel and a 16-metre ring off Corsica

[Watch the ledge at 2:05](https://www.youtube.com/watch?v=jqa0VKi85aI&t=125s) · [See the measurements](data/arcs) · [Repeat the tests](src/arcs) · [Previous shore profiles](CHANNELS.md)

**The new Corsican lead is a measurable ring in the seabed. Its age and origin remain open.** It appears in two 2018 laser surveys near the eastern side of the Gulf of Saint-Florent. A vegetation boundary provides a plausible explanation for its shape. At Pointe de Cabuel, a dive film shows the right kind of terrain, but I could not place the camera on the specific ridge. Neither feature qualifies as a newly established archaeological site older than about 1200 BCE.

[Follow-up in Sardinia and France](TIDES.md) · [Fourteen more French aerial profiles](data/tides/french_profiles.csv)

## What the Cap Estel film shows

[OCTOPUSSEA’s dive film](https://www.youtube.com/watch?v=jqa0VKi85aI) names Cap Estel, Èze, as the first dive and a wreck at Monaco as the second. [Local dive descriptions](https://zplongee.fr/spot/326/cap-estel-eze) identify Cap Estel with the headland at Pointe de Cabuel. The description gives a dive depth down to 32 m. It does not give the depth of each scene.

| Sampled time | Observation | Interpretation |
|---|---|---|
| [0:12](https://www.youtube.com/watch?v=jqa0VKi85aI&t=12s) and [0:17](https://www.youtube.com/watch?v=jqa0VKi85aI&t=17s) | Building, lawn and a pool looking out to sea | Surface context. A cut separates it from the underwater views. |
| [0:37](https://www.youtube.com/watch?v=jqa0VKi85aI&t=37s) to [1:12](https://www.youtube.com/watch?v=jqa0VKi85aI&t=72s) | A diver passes between steep faces in a narrow rock opening | Consistent with the local cave and fissure descriptions. No reliable link to the shallow test line. |
| [1:45](https://www.youtube.com/watch?v=jqa0VKi85aI&t=105s), [2:05](https://www.youtube.com/watch?v=jqa0VKi85aI&t=125s), [2:25](https://www.youtube.com/watch?v=jqa0VKi85aI&t=145s) and [2:43](https://www.youtube.com/watch?v=jqa0VKi85aI&t=163s) | Long blades of grass on a raised, uneven edge, fish and darker water beyond | Best visual match. No mapped camera track, fixed scale or distinctive built courses in these samples. |
| [3:03](https://www.youtube.com/watch?v=jqa0VKi85aI&t=183s) | Rectangular windows inside the wreck after a fade | Excluded. The straight edges belong to the other dive. |

A useful safeguard is to measure where a dive guide would actually send the viewer. The pins in [PADI](https://www.padi.com/dive-site/france/cap-estel/), [ZPlongée](https://zplongee.fr/spot/326/cap-estel-eze) and the [sports directory](https://www.cartes-2-france.com/sport/E001I060590009/cap-estel-pointe-cabuel.php) are roughly 139, 139 and 214 m from the nearest point of the 40 m test line, respectively. They are approximate references. Divers can move well away from a pin. [Pin calculations](data/arcs/pins.csv)

I also checked [iNaturalist photographs](https://api.inaturalist.org/v1/observations?swlat=43.715&swlng=7.372&nelat=43.721&nelng=7.38&photos=true&per_page=200) and [GBIF still-image records](https://api.gbif.org/v1/occurrence/search?decimalLongitude=7.372%2C7.38&decimalLatitude=43.715%2C43.721&mediaType=StillImage&limit=300) in a small box around the cape. The searches returned 21 and 14 records respectively, which may overlap. A [sea slug photograph](https://www.gbif.org/occurrence/3985728057) plots about 248 m from the line with 61 m uncertainty. The [GBIF moving-image query](https://api.gbif.org/v1/occurrence/search?decimalLongitude=7.372%2C7.38&decimalLatitude=43.715%2C43.721&mediaType=MovingImage&limit=300) returned no records there. These checks cannot rule out other private or public footage.

## What the laser actually measured at Cabuel

![Four days of elevation profiles and three distinct published dive-location markers at Cabuel](figures/arcs/cabuel.png)

The [PACA release](https://diffusion.shom.fr/donnees/altimetrie-littorale/litto3d-paca-2015.html) has a 2015 product date. Its tile metadata lists a RIEGL VQ-820-G and LADS Mk III in June 2012. The [2015 data specification, pp. 10–11](https://services.data.shom.fr/static/specifications/DC_Litto3D.pdf#page=10) separates mixed topographic and bathymetric laser measurements from dedicated bathymetric laser returns. I used classes 20 and 30 and the acquisition times, recovering four survey days. The 1 m grid spacing is not the density or accuracy of every raw measurement.

The earlier [Cabuel profile](CHANNELS.md) selected the axis and the part that looked raised. I kept those choices, split the returns by day and compared the axis with bands 7 m to either side. Differences below are heights above the higher flank. The first method fits a common along-line slope. The second compares returns with nearby flank measurements within 1.5 m along the track.

| June 2012 | Middle 14–34 m, slope adjusted | Middle, nearby medians | Shoreward 34–46 m, nearby medians |
|---|---:|---:|---:|
| 10 | 0.65 m | 0.38 m | 0.03 m |
| 17 | 0.60 m | 0.54 m | 0.05 m |
| 18 | 0.70 m | 0.55 m | 0.01 m |
| 25 | 0.78 m | 0.78 m | 0.09 m |

[Acquisition groups](data/arcs/days.csv) · [All comparisons by day and instrument class](data/arcs/cabuel.csv)

The middle persists. The shoreward result depends on method, with a smaller 0.13–0.24 m rise in the slope model. The first and last survey days have only three paired central points each in the middle segment. These are repeat observations from one programme, selected after seeing the pooled profile. The [1980 dive study, section 6](https://repository.naturalis.nl/pub/504050/BD1980050001004.pdf#page=5) describes a rocky seagrass shelf off this cape. The film and repeated relief are consistent with such a shelf.

## A separate search of Corsican waters

I retrieved **354 one-metre terrain files from 32 packages** in the [Corsican bathymetric lidar series](https://diffusion.shom.fr/l3d-mar-corse-2017-2018.html). These include the Gulf of Ajaccio, parts of the southwest, the north coast and Cap Corse. There were 351 distinct kilometre squares. Of those, 172 held at least some terrain within the comparison band from −15 to −2.6 m IGN78. Counting overlapping parts once gives **32.400667 km²** in this band. The shortest gap from any new tile to the indexed earlier project footprints was 2.236 km. This establishes new coverage for Soundings only.

The previous straight-line search found 6,343 segments and 156 pairings, including four near-right angles. One set of highly ranked parallels occurs amid a broad field of similarly aligned ridges. A corner about 110 m north of the ring described below comprises two short ridges among many irregular hollows. Neither alignment independently indicates a settlement. [Segments](data/arcs/ridges.csv) · [Pairs](data/arcs/pairs.csv)

The new test looked for a raised rim even if there was no straight wall. It checked 36 directions at four radii. A direction counted if the rim stood more than 12 cm above both an inner and outer point, each 4 m away. The count includes partial arcs. Candidate centres have their own depth and gap filters.

| Radius | Eligible centre and radius tests | Retained fits |
|---|---:|---:|
| 8 m | 2,598,604 | 2,885 |
| 12 m | 2,453,153 | 323 |
| 18 m | 2,275,642 | 16 |
| 26 m | 2,071,494 | 0 |
| **Total** | **9,398,893** | **3,224** |

[Coverage and overlap](data/arcs/cells.csv) · [All trials by tile](data/arcs/coverage.csv) · [Retained arcs](data/arcs/arcs.csv)

## Ring B in the Gulf of Saint-Florent

![The northern Corsican ring on lidar, with the mapped seagrass boundary in gold and a profile of the surrounding terrain](figures/arcs/ring.png)

The fitted circle is 16 m across. The centre of the grid is at −6.65 m and the 8 m annulus has a median elevation of −4.57 m. The difference of about 2.1 m describes the hollow relative to the rim. A separate, stricter measure asks how far the rim rises above the higher flank, usually the outer one.

| Source at ring B | Raised directions | Median difference above higher flank |
|---|---:|---:|
| Smoothed elevation grid | 30 / 36 | 0.362 m |
| Source points on 11 February 2018 | 31 / 36 | 0.445 m |
| Source points on 3 September 2018 | 33 / 36 | 0.440 m |
| All available source points pooled | 34 / 36 | 0.422 m |

**How much depends on the cutoff?** The same 31 directions exceed 12 cm on both days. At 25 cm, 25 directions still pass on both days. At 50 cm only 12 do. The circle is much less continuous at demanding thresholds. [Joint results by threshold](data/arcs/thresholds.csv)

The [Shom product description, pp. 2–3](https://services.data.shom.fr/static/specifications/Readme-Produit-maritime-Litto3DCorse-2017-2018.pdf#page=2) gives 95% vertical accuracy specifications better than 40 cm for the shallow channel and 50 cm for the deep one. These apply to positioning. The 12 cm screen is a search setting. Nearby returns can share errors, and each of several spokes can use the same returns. Neither the accuracy specification nor the share of spokes provides an archaeological confidence level.

The two dates agree closely. For 26 directions, the fitted rim also stands more than 12 cm above every comparison at 4, 12, 16, 20 and 24 m. No one of 1,280 other nearby test centres matched the selected centre’s 30 passing grid spokes. The closest competitor, 21 m west and 12 m north, had 21. The surrounding search used the same selected radius and the same underlying terrain. These are spatially dependent comparisons after a large search. They do not establish a confidence level. [Radial profile](data/arcs/radial.csv) · [Wider test](data/arcs/surroundings.csv) · [Local comparisons](data/arcs/offsets.csv)

### The strongest competing explanation

The [OFB habitat query for the ring](https://wxs.ofb.fr/geoserver/habitat/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=habitat%3Aeco_med_herbier_posidonia_oceanica_2022_pol_3857&outputFormat=application%2Fjson&srsName=EPSG%3A2154&bbox=1217473%2C6197976%2C1217673%2C6198176%2CEPSG%3A2154) places the centre in a gap and 90.8% of the circumference within mapped *Posidonia*. Polygon 76290 cites aerial and acoustic interpretation, field validation in summer 2011 and a mapping scale of 1:20,000. This is useful independent context. It cannot locate individual stones. The OFB layer is a 2022 compilation. The cited [CAPCORAL 2 campaign](https://campagnes.flotteoceanographique.fr/campagnes/11060120/) does not by itself establish a sonar pass over this specific shallow ring.

The 2020 [Abadie and Viala survey of Saint-Florent](https://data.ofb.fr/catalogue/Donnees-geographiques-OFB/api/records/cd3d0811-625e-48f9-9398-00213da9da29/attachments/Seaviews_CaracterisationBiocenosesMarinesSaintFlorent_RapportFinal_V1.pdf) used acoustic and video methods. The published habitat layer’s eastern limit, 9.30032° E, falls roughly 1.2 km west of the circle. A shared bay name would have given a false impression of coverage.

[Research on seagrass patch formation](https://www.frontiersin.org/journals/ecology-and-evolution/articles/10.3389/fevo.2019.00190/full) describes both natural and human disturbances, including a circular hollow in the root mat. I also tested 768 synthetic scenes. The algorithm recovered all 128 high banks and all 128 idealized raised patches with gaps. It recovered 20 of 128 low banks and zero intended circles on plain slopes, simple depressions or missing strips. **The test detects shape. It cannot tell what made the rim.** [All trials](data/arcs/controls.csv)

### Ten features checked against original survey points

The selection includes seven leading 8 m fits and three wider examples. The ranking changed once the raw points replaced interpolated terrain. The highest grid score, A, fell to 18 of 36. Row letters here are local to Corsica. Cabuel was called B in the previous mainland report.

| Corsica | Radius | Grid spokes | Source spokes raised / usable | Rim in mapped seagrass | Current IGN frame |
|---|---:|---:|---:|---:|---|
| A | 8 m | 31 | 18 / 36 | 9% | [View](figures/arcs/A-current.jpg) |
| B | 8 m | 30 | 34 / 36 | 91% | [View](figures/arcs/B-current.jpg) |
| C | 8 m | 30 | 24 / 36 | 59% | [View](figures/arcs/C-current.jpg) |
| D | 8 m | 30 | 24 / 36 | 100% | [View](figures/arcs/D-current.jpg) |
| E | 8 m | 29 | 21 / 36 | 94% | [View](figures/arcs/E-current.jpg) |
| F | 8 m | 29 | 23 / 35 | 0% | [View](figures/arcs/F-current.jpg) |
| G | 8 m | 29 | 24 / 36 | 0% | [View](figures/arcs/G-current.jpg) |
| H | 12 m | 26 | 16 / 35 | 0% | [View](figures/arcs/H-current.jpg) |
| I | 12 m | 24 | 22 / 36 | 98% | [View](figures/arcs/I-current.jpg) |
| J | 18 m | 18 | 14 / 36 | 94% | [View](figures/arcs/J-current.jpg) |

[Targets](data/arcs/targets.csv) · [Every date](data/arcs/profiles.csv) · [Every spoke](data/arcs/spokes.csv) · [Habitat](data/arcs/seagrass.csv) · [40 aerial requests](data/arcs/photos.csv)

For B, compare [1950–65](figures/arcs/B-1950-1965.png), [1965–80](figures/arcs/B-1965-1980.png) and [2000–05](figures/arcs/B-2000-2005.jpg). Patches in the surrounding seabed recur, but I could not trace a complete constructed ring through the photographs. Glare and surface waves obscure detail. Zero mapped cover at F, G or H means no intersection with this particular layer. It does not identify the substrate.

## Age and prior work

The obvious visual comparison is the [Cap Corse ring field surveyed by Gombessa](https://www.college-de-france.fr/en/news/documentary-cap-corse-le-mystere-des-anneaux-with-pr-edouard-bard). That survey describes 1,417 circles on a deep plain over 100 m below the surface, roughly 20 km offshore. The shallow feature here lies in a different setting. The similarity in diameter alone cannot transfer an explanation or a date.

[Regional sea-level research](https://cris.unibo.it/handle/11585/771723) puts late Neolithic relative sea level around 3.8 m below present mean sea level in Corsica. Ring B is deep enough to question whether its rim was dry even then. Elevations in IGN78 and mean sea level require local reconciliation. A shoreline history cannot date a reef, a submerged construction or a gap that developed underwater.

[The Saint-Florent archaeological inventory](https://journals.openedition.org/adlfi/23500) gives a reason to look for prehistoric activity in the region. The [Mortella investigations](https://archeologie.culture.gouv.fr/archeo-sous-marine/fr/mortella-3-saint-florent-haute-corse) show that parts of the gulf have already received underwater archaeological attention. I found no published identification of this exact rim as a prehistoric structure. That search does not rule out unpublished survey records.

A useful discriminating observation would be a georeferenced close view across the centre, rim and outer slope showing the exposed material. Continuous root mat, bedrock and jointed stonework predict different sections. A date would still need a secure association with construction. The present evidence supports a terrain observation and leaves human origin, pre-collapse age and novelty unverified.

[Methods and replay](src/arcs) · [Source credits](NOTICE.md)
