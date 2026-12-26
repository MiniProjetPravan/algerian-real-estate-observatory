# Contours géographiques — référentiel de 58 wilayas

Source: [samdace/Algeria-Cities-GeoJson](https://github.com/samdace/Algeria-Cities-GeoJson), `algeria-cities.json` (MIT, original license retained in `LICENSE.txt`).

- Source URL: `https://raw.githubusercontent.com/samdace/Algeria-Cities-GeoJson/main/algeria-cities.json`
- Source Git blob SHA-1: `9253bfeae7d69289337ba8ff9329adde1ed345ec`
- Source file SHA-256: `e6e676e5df75268c4333224305f884ff3d1019008df388cf4fd100af851258ae`
- Source feature count: 58 Polygon/MultiPolygon features.

The source's 58 names were joined to the actual Phase 3 database's 58 provider wilaya identifiers via normalized names (case, accents and punctuation). Two explicit spelling mappings were required: `MENIAA` → `DZ058` (El Menia), `MEGHAIER` → `DZ057` (El Meghaier). All 58 identifiers matched uniquely. The GeoJSON supplied in `wilayas.geojson` preserves the upstream geometry coordinates and replaces only the properties with `wilaya_id`, `name` and `source_name`. No population or other geographic indicators are imported from this file. In particular, its undocumented population placeholder values are discarded.

The geometry is an open third-party outline for the database's historical 58-wilaya reference and is not an authoritative current administrative survey. For the commune level, the dashboard uses the existing Open Admin Data reference coordinates and displays point symbols over subdued wilaya boundaries. No commune boundaries or population density are inferred.

Reference for the historical 58-wilaya administrative nomenclature: [ONS, Code géographique national 2021](https://www.ons.dz/IMG/pdf/code_geo_2021.pdf).
