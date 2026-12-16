# Rights and attribution

## Original contributions

To the extent permitted by law, the contributors dedicate the original code, interface, research text, annotations and original numerical analysis in this repository to the public domain under [CC0 1.0 Universal](LICENSE). The [legal code](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en) includes a fallback licence where waiver is ineffective. No attribution is requested for these original contributions. This dedication extends only to rights the contributors can waive. It cannot waive rights in the sources below. Keep the relevant credits with copies or adaptations that use those sources.

## Sources incorporated in the release

* **Satellite observations.** Contains modified Copernicus Sentinel data (2018–2026). The separate Cyprus hunt contains modified Copernicus Sentinel data (2020–2025). Sentinel-2 Level-2A data were accessed via [Earth Search and AWS Open Data](https://registry.opendata.aws/sentinel-2-l2a-cogs/). Subsetting, differencing, masking, temporal compositing and false colour are by this project. [Sentinel data terms](https://ewds.climate.copernicus.eu/licences/ec-sentinel) and [Copernicus Data Space](https://dataspace.copernicus.eu/terms-and-conditions). No endorsement is implied.
* **Ancient Ports.** Arthur de Graauw and collaborators, [Ancient Ports – Ports Antiques](https://www.ancientportsantiques.com/docs-pdf/), [catalogue workbook](https://www.ancientportsantiques.com/wp-content/uploads/Documents/GE/AncientPorts.xlsx), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Requested underlying citation — de Graauw, A. et al. 2014. “Geodatabase of Ancient Ports and Harbors,” DARMC Scholarly Data Series, Data Contribution Series # 2013-2. DARMC, Center for Geographic Analysis, Harvard University, Cambridge MA 02138. Selected records, coordinates, shortened and normalized names, facility flags, IDs, distance associations and derived comparisons appear throughout the tables and atlas. The upstream workbook is not redistributed.
* **Pleiades.** © The [Pleiades contributors](https://pleiades.stoa.org/), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). [Downloads](https://pleiades.stoa.org/downloads) and [GIS data](https://atlantides.org/downloads/pleiades/gis/). Representative points were filtered, indexed and used to calculate distances and identify nearest places. Follow the atlas links for individual place authors and histories. The GIS archive is not redistributed.
* **Basemap.** Made with [Natural Earth](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/), clipped and simplified from 1:10m land polygons. [Public domain](https://www.naturalearthdata.com/about/terms-of-use/).
* **Cyprus pilot only.** Aerial photography © Republic of Cyprus, Department of Lands and Surveys. [INSPIRE Orthoimagery](https://www.data.gov.cy/en/dataset/487), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reprojected, cropped and brightened, included in docs/hunt.html.

Imagery files, data tables and the bundled atlas combine materials from these sources. CC0 does not supersede any applicable source conditions. The papers, reports and map providers linked from the atlas and field notes retain their own rights. No commercial basemap imagery or copies of those papers are bundled. Third-party software dependencies have their own licences.

## Snapshot identifiers

Data retrieved on 15 December 2026. These upstream downloads can change. The SHA-256 hashes below identify the exact inputs used for the catalogue and comparison stages.

| Source | SHA-256 |
| --- | --- |
| AncientPorts.xlsx | d8eb8e0aafd0e6b99df7214d11facc28e9d417b831a56e30640518da45e71dcd |
| pleiades_gis_data.zip | a24e0f96acb38e4dfa587a416be4fc56e9520444ad49f0cd4a45c93ad012d29a |

Individual satellite source IDs, acquisition dates and addresses are in [the main manifest](data/windows.json) and [the Iunca manifest](data/iunca.json).


The follow-up uses [additional Sentinel scenes](data/additional-scenes.json). Aggregate spatial checks reference EMODnet Seabed Habitats (2023), [Posidonia oceanica, habitat 1120](https://services7.arcgis.com/5pKbptIoe9eadvgQ/arcgis/rest/services/Posidonia_oceanica_2022/FeatureServer/1), which includes UNEP-WCMC and Short FT (2021), Global Distribution of Seagrasses v7.1. No polygons are redistributed. Quarry distances reference Russell, B. J. (2013), [Gazetteer of Stone Quarries in the Roman World, version 1.0](https://oxrep.classics.ox.ac.uk/databases/stone_quarries_database/372to392/), accessed 15 December 2026. The quarry database is not bundled.
