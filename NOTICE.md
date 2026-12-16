# Rights and attribution

## Original contributions

To the extent permitted by law, the contributors dedicate the original code, interface, research text, annotations and original numerical analysis in this repository to the public domain under [CC0 1.0 Universal](LICENSE). The [legal code](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en) includes a fallback licence where waiver is ineffective. No attribution is requested for these original contributions. This dedication extends only to rights the contributors can waive. It cannot waive rights in the sources below. Keep the relevant credits with copies or adaptations that use those sources.

## Sources incorporated in the release

* **Satellite observations.** Contains modified Copernicus Sentinel data (2018–2026). The separate Cyprus hunt contains modified Copernicus Sentinel data (2020–2025). Sentinel-2 Level-2A data were accessed via [Earth Search and AWS Open Data](https://registry.opendata.aws/sentinel-2-l2a-cogs/). Subsetting, differencing, masking, temporal compositing and false colour are by this project. [Sentinel data terms](https://ewds.climate.copernicus.eu/licences/ec-sentinel) and [Copernicus Data Space](https://dataspace.copernicus.eu/terms-and-conditions). No endorsement is implied.
* **Ancient Ports.** Arthur de Graauw and collaborators, [Ancient Ports – Ports Antiques](https://www.ancientportsantiques.com/docs-pdf/), [catalogue workbook](https://www.ancientportsantiques.com/wp-content/uploads/Documents/GE/AncientPorts.xlsx), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Requested underlying citation — de Graauw, A. et al. 2014. “Geodatabase of Ancient Ports and Harbors,” DARMC Scholarly Data Series, Data Contribution Series # 2013-2. DARMC, Center for Geographic Analysis, Harvard University, Cambridge MA 02138. Selected records, coordinates, shortened and normalized names, facility flags, IDs, distance associations and derived comparisons appear throughout the tables and atlas. The upstream workbook is not redistributed.
* **Pleiades.** © The [Pleiades contributors](https://pleiades.stoa.org/), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). [Downloads](https://pleiades.stoa.org/downloads) and [GIS data](https://atlantides.org/downloads/pleiades/gis/). Representative points were filtered, indexed and used to calculate distances and identify nearest places. Follow the atlas links for individual place authors and histories. The GIS archive is not redistributed.
* **Basemap.** Made with [Natural Earth](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/), clipped and simplified from 1:10m land polygons. [Public domain](https://www.naturalearthdata.com/about/terms-of-use/).
* **Cyprus pilot.** Aerial photography © Republic of Cyprus, Department of Lands and Surveys. [INSPIRE Orthoimagery](https://www.data.gov.cy/en/dataset/487), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reprojected, cropped and brightened, included in docs/hunt.html.

Imagery files, data tables and the bundled atlas combine materials from these sources. CC0 does not supersede any applicable source conditions. The papers, reports and map providers linked from the atlas and field notes retain their own rights. No commercial basemap imagery or copies of those papers are bundled. Third-party software dependencies have their own licences.

## Snapshot identifiers

Data retrieved on 15 December 2026. These upstream downloads can change. The SHA-256 hashes below identify the exact inputs used for the catalogue and comparison stages.

| Source | SHA-256 |
| --- | --- |
| AncientPorts.xlsx | d8eb8e0aafd0e6b99df7214d11facc28e9d417b831a56e30640518da45e71dcd |
| pleiades_gis_data.zip | a24e0f96acb38e4dfa587a416be4fc56e9520444ad49f0cd4a45c93ad012d29a |

Individual satellite source IDs, acquisition dates and addresses are in [the main manifest](data/windows.json) and [the Iunca manifest](data/iunca.json).


The follow-up uses [additional Sentinel scenes](data/additional-scenes.json). Aggregate spatial checks reference EMODnet Seabed Habitats (2023), [Posidonia oceanica, habitat 1120](https://services7.arcgis.com/5pKbptIoe9eadvgQ/arcgis/rest/services/Posidonia_oceanica_2022/FeatureServer/1), which includes UNEP-WCMC and Short FT (2021), Global Distribution of Seagrasses v7.1. No polygons are redistributed. Quarry distances reference Russell, B. J. (2013), [Gazetteer of Stone Quarries in the Roman World, version 1.0](https://oxrep.classics.ox.ac.uk/databases/stone_quarries_database/372to392/), accessed 15 December 2026. The quarry database is not bundled.

## Coastal archive

The [image log](data/archive.csv) tracks the provider, source URL, credit page, date or product series, coordinates, grid, dimensions and SHA-256 of each published file. The crops remain subject to the following terms.

* **CAST.** CORONA imagery courtesy of the **Center for Advanced Spatial Technologies, University of Arkansas/U.S. Geological Survey**. The [CORONA Atlas & Referencing System](https://corona.cast.uark.edu/) by the Center for Advanced Spatial Technologies, University of Arkansas, is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The CORONA image crops in `docs/plates`, identified by provider CAST in the image log, are released under **CC BY-SA 4.0**. The same terms apply to the CAST frame catalogue excerpt in [the intersection table](data/corona-coverage.csv). Images were cropped from the georeferenced source TIFFs, encoded as lossless 8-bit PNGs and displayed at approximate ground aspect ratio. The viewer can change brightness and zoom. Individual TIFFs are linked in the image log and may be several GB.
* **ICV.** © Generalitat Valenciana, Institut Cartogràfic Valencià. [Open data catalogue](https://dadesobertes.gva.es/es/dataset/?organization=icv), including the Army Map Service Series A and B flights. Aerial orthophoto extracts served by the ICV WMS under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the individual catalogue pages linked under credit and the AccessConstraints field in the corresponding WMS capabilities.
* **IGN.** Sistema Cartográfico Nacional de España, [scne.es](https://www.scne.es/), Instituto Geográfico Nacional, CNIG and the PNOA partners. [Historical orthophotos](https://www.ign.es/wms/pnoa-historico?SERVICE=WMS&REQUEST=GetCapabilities) including the American Series B, OLISTAT, SIGPAC and annual PNOA coverage, and [PNOA máxima actualidad](https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&REQUEST=GetCapabilities). Both services specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and scne.es. See [PNOA flight information](https://pnoa.ign.es/web/portal/pnoa-imagen/fotogramas-y-ortofotos-historicas).
* **DLS.** Aerial photography © Republic of Cyprus, Department of Lands and Surveys. The six coastal archive extracts use the [2014 INSPIRE Orthoimagery product](https://www.data.gov.cy/en/dataset/487), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This extends the use described for the pilot above.

Aerial JPEGs are cropped, projected and sampled by the source services. The viewer scales the images and permits local display adjustments. The four lines at Calp are an optional annotation. The same source terms apply to the images in any standalone version. No endorsement is implied.

Esri, Vantor and other contributors to [World Imagery](https://www.arcgis.com/home/item.html?id=c03a526d94704bfb839445e80de95495) retain their rights. The modern guide contains factual point metadata, links and original notes. The French [IGN orthophoto service](https://data.geopf.fr/wms-r/wms?SERVICE=WMS&REQUEST=GetCapabilities), the linked map services and reports have their own terms. No third-party map screenshots, French aerial extracts, chart images or report pages are distributed.

## Catalan seabed

Geoinformació de l’Institut Cartogràfic i Geològic de Catalunya (ICGC), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [topobathymetric model](https://www.icgc.cat/ca/Geoinformacio-i-mapes/Dades-i-productes/Elevacions/Batimetria) and [territorial orthophotos](https://www.icgc.cat/ca/Geoinformacio-i-mapes/Dades-i-productes/Imatge/Ortofoto-Territorial) supplied the maps, imagery and elevation queries. The seabed viewer distributes regional JPEG extracts as served and cropped or contrast-scaled shaded relief PNGs. Markings, profile plots, measurements, screening and case descriptions by this project. The [manifest](data/seabed/imagery.csv) lists service requests and hashes, including additional reference-only images. File year codes 1945, 1956 and 1986 denote the 1945–46, 1956–57 and 1983–89 series respectively.

Habitat and substrate references, polygon IDs and derived spatial comparisons use Generalitat de Catalunya, [Hàbitats marins and Tipus de fons marí](https://agricultura.gencat.cat/ca/serveis/cartografia-sig/bases-cartografiques/habitats/habitats-marins/), accessed 15 December 2026. [Generalitat reuse information](https://web.gencat.cat/ca/avis_legal/). No regional polygon geometries, reports or external guide illustrations are bundled. Provider rights and attribution obligations remain in force. No provider has endorsed the analysis.

Artificial reef zone references, the approximate PSA1 boundary markings and calculated distances use Generalitat de Catalunya, [Ordenació de l’espai marítim](https://agricultura.gencat.cat/ca/serveis/cartografia-sig/serveis-web-geografics/), layer OEM_ESCULLSARTIFICIALS. The [area queries](data/seabed/reef-maps.csv) and [point queries](data/seabed/reefs.csv) identify the inputs. No copies of the regional reef maps are included.
