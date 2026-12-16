# Does a survey cross the Pokrivenik alignment?

[Open the comparison and coverage map](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/crossings.html) · [Catalogue requests](data/crossings/sources.csv) · [Laser samples](data/crossings/laser.csv) · [Photographs](data/crossings/imagery.csv)

**No public sonar transect or underwater video that could be placed on the 84.6 m feature was verified.** Two hydrographic records cover other parts of the bay. The additional northern search recovered real archaeological context, but no previously unknown feature can be attributed to the period before about 1200 BCE with 95% confidence.

## Hvar, a narrower search

The [local toponymic inventory](https://www.topohvar.at/topo/orte/za/za-au-10-1/) puts **Rosohatica** (ZA-AU-22) in the small western inlet containing [K045-L05](PREHISTORY.md). It separately lists Milna to the north and Smričevica to the south. This matters when evaluating material tagged simply Pokrivenik or Pokrvenik. A [municipal plan](https://jelsa.hr/wp-content/uploads/2025/Jelsa-2-25-1.pdf#page=10) includes Rosohatica among beach nourishment locations. A plan does not demonstrate that work occurred on the line. The photographic feature already appears in the 2014–16 series.

Distances below are minima to the full fitted segment in EPSG:3765. The line follows a change in colour in the water. It has no demonstrated construction date. In particular, the [Badanj Cave excavations](https://hrcak.srce.hr/file/44416#page=4) cannot assign it the age of charcoal or pottery on land.

| Record | Closest checked position | Evidence |
|---|---:|---|
| [Croatian Hydrographic Institute](https://geoadriatic.hhi.hr/en/), OHI_2022_014 | 296.1 m | Bathymetry associated with installation of the west–east fibre link. The published polygon misses the feature. |
| HHI historical raster catalogue, Lp027a | 510.8 m | 1960 sheet, scale 1:2,000. Footprint only. The sensor is unspecified. |
| [NASA OpenAltimetry](https://openaltimetry.earthdatacloud.nasa.gov/data/), ATL24 track 1067, gt1r, 4 June 2020 | 151.4 m | Nearest position on mapped trees. Nearest position of this beam on mapped permanent water was 225.0 m away. |
| [NASA OpenAltimetry](https://openaltimetry.earthdatacloud.nasa.gov/data/), ATL24 track 1067, gt2l, 2 June 2021 | 259.6 m | 963 returned positions in the small query box. The plotted line simplifies the horizontal track. No depth was transferred to the target. |
| [OPKK drop-camera records](https://ipt-bioatlas.bioportal.hr/resource?r=habitat_mapping_drop_down_camera_marine_species_observations&v=1.0) | 659.7 m from midpoint | The closest observation in the [earlier comparison](data/prehistory/field.csv) is far outside the feature. Biological occurrence data do not supply the camera footage. |

**Other coverage.** HHI’s separate OPO layer returned zero matching footprints for the bay box. The [NOAA NCEI catalogues](https://www.ncei.noaa.gov/products/bathymetry) returned zero matching multibeam surveys, bathymetry tracklines, side-scan tracks, sub-bottom profiles and crowdsourced bathymetry tracks within the bay selection. The [EMODnet](https://emodnet.ec.europa.eu/en/bathymetry) high-resolution showcase layer returned no footprint there. General source references and gridded products are too indirect to identify individual stones. The [C-MAP community chart](https://www.genesismaps.com/SocialMap/Index?mwID=1078668) was listed but did not render during this check. This is an access gap. Local or unpublished surveys may exist.

**Footage.** I checked Croatian and multilingual variants, including Rosohatica, Raskovica, Pokrivenik, Pokrvenik, Zastražišće, and searches for snorkelling and underwater fishing. I sampled two public films, [Adria Databanka](https://www.youtube.com/watch?v=Jt_ebSiSG2w) and [Pokrivenik Bay](https://www.youtube.com/watch?v=iUC1H_veiCk). The sampled views showed the wider bay, people, boats and shoreline. I could not geolocate any underwater sequence to the line. This was a sample, not a frame-by-frame negative result. The [More i Krš field report, pp. 21–23](https://moreikrs.hr/wp-content/uploads/2022/02/Studija-zastite-podmorja-ekoloske-mreze-Natura-2000-na-sidristima-Splitsko-dalmatinske-zupanije-%E2%80%93-faza-II.pdf#page=21) documents diving in the bay but does not resolve the feature. The [Navily anchorage](https://www.navily.com/mouillage/cave-pokrivenic/15504) is also in a different position.

**Laser caveat.** [ATL24](https://nsidc.org/data/atl24/versions/2) is an along-track laser product. The public responses used here contain beam names and latitude, longitude and elevation tuples. We tested spatial coverage only. We did not treat every return as a seabed measurement. For the [Hvar beam comparison](data/crossings/hvar-beams.csv), we looked up the 10 m WorldCover 2021 v200 class of each sampled position in increasing order of distance. Class 10 indicates trees and 80 indicates permanent water. This is an approximate coastline check and cannot classify an individual laser return. The [attempt list](data/crossings/laser-attempts.csv) includes missing responses. The [manifest](data/crossings/laser.csv) records successful responses, including those with empty series. Date selection favoured summer and included both broad searches and smaller boxes. Timeouts and absent tracks were not converted into zero-depth observations. These queries do not constitute an exhaustive search of the mission archive.

## New search in northern Croatia

The [80 new windows](data/crossings/windows.csv) are 3.2 km squares on a separate grid, at least 850 m from earlier project footprints in the projected comparison. The search favoured near-shore water, small islets and little built land, with sectors across Istria, Kvarner and northern Dalmatia. Four requested images were blank. The remaining 76 include partial coverage, land and an inland reservoir. This is a count of requests, not 80 archaeological locations.

The [previous detectors](src/prehistory) retained 1,172 circular fits and 826 lines on DGU 2024 imagery. [WorldCover](https://doi.org/10.5281/zenodo.7254221) centre and sample checks plus image brightness retained 828 for review. The 20 selected examples include 12 marine lines, one inland line and seven radial fits. Each was compared in five photo products, with 2014–16 added last. The [fixed profiles](data/crossings/profiles.csv) use 420 m frames requested at 0.25 m spacing. A positive line contrast and first place against all 11 rotations in all five products was observed for five marine lines. Selection included conspicuous features and controls, so this fraction cannot estimate archaeological probability.

| Mark | What the comparison establishes |
|---|---|
| [Košljun Q014-L15](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/crossings.html#Q014-L15) | The 40.7 m fitted section follows a curve near the island. A **distinct** broader crossing runs south towards Prniba in the [wide 2018 photograph](docs/crossings/wide_Q014-L15_2018.jpg). A [regional publication](https://ju-priroda.hr/wp-content/uploads/2018/02/SimplyBeautiful-PGZ-compressed-v2.pdf#page=117) raised questions about crossing and fishing functions. The [2019 field survey](https://seadria.hr/en/bastina/prapovijesni-nasip-kosljun-prniba-uvala-trojna) places an associated bone in 731–399 BCE. The crossing is known and later than the cutoff. The date cannot be assigned to the curve. |
| [Školjić Q037-L02](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/crossings.html#Q037-L02) | Intersecting boundaries near Privlački gaz. [Šućur and Mustać, figures 24–25](https://hrcak.srce.hr/en/file/335393#page=42) document roads and saltworks in the area. This later use is a strong competing explanation. |
| [Podkujni Q063-L02](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/crossings.html#Q063-L02) | The HHI polygon for **OHI_2017_037**, an anchorage bathymetry survey, intersects this line. [County notices](https://www.pgz.hr/ustroj/upravna-tijela/upravni-odjel-za-pomorsko-dobro-promet-i-veze/javni-pozivi-za-ishodenje-lokacijskih-dozvola/) identify the anchorage. Actual survey points were not available in the catalogue response. A pale strip within mapped sand remains ambiguous. |
| [Molat Q020-L01](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/crossings.html#Q020-L01) and [Škarda Q015-L11](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/crossings.html#Q015-L11) | Persistently bright projection and dark edge respectively. The marine map identifies sand with algae and an algal community. There is no diagnostic plan or dated material. |

[Trnovica](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/crossings.html#Q048-L08) failed the last directional test. A drop-camera observation of algae at 5.25 m depth was 49.5 m from the middle of the fit, with a reported position uncertainty of 30 m. The proximity does not identify the underwater material. An apparent [fish farm](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/crossings.html#Q025-L01), [wake](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/crossings.html#Q058-L02) and [reservoir](https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/crossings.html#Q050-L01) illustrate other ways a search can mislead.

## Recheck

Install [requirements](requirements.txt). The first two commands use only the repository. The final command fetches the search imagery, survey outlines and laser samples into a local cache. The service responses can change, so comparisons may fail against newer releases.

```sh
python src/crossings/verify.py
python src/crossings/build.py
python src/crossings/verify.py --survey --catalogue --laser
```

The [mark table](data/crossings/marks.csv) uses the previous grid conventions. It adds distances to camera observations and to the nearest HHI, OPO and raster footprints. For a line the catalogue distance is measured to the segment, for a circle to its centre. A displayed 0.0 can also mean less than 0.05 m. These are indexes of survey extents, not observations of archaeological remains. Habitat references and additional chart URLs are [here](data/crossings/habitat.csv). See [credits and licensing](NOTICE.md).
