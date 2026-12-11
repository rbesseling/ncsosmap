# New Caledonia 2024 unrest: damage map

An interactive map and timeline of the buildings damaged, the barricades and the deaths during the unrest that began in New Caledonia in May 2024.

- Carte (français, default): https://rbesseling.github.io/ncsosmap/
- Chronologie (français): https://rbesseling.github.io/ncsosmap/nc-2024-timeline.fr.html
- Map (English): https://rbesseling.github.io/ncsosmap/nc-2024-damage-map.html
- Timeline (English): https://rbesseling.github.io/ncsosmap/nc-2024-timeline.html

Each page is a single self-contained HTML file. Sources are listed in the map's Sources tab. Photos are loaded from the publishers' own sites and remain their property.

## Data

The dataset is in [`data/`](data/) as CSV files, with GeoJSON copies in `data/geojson/`. Every record has a permanent ID. See [`data/README.md`](data/README.md) for the columns, codes and limits. The dataset is licensed under the [ODbL 1.0](data/LICENSE.md); photos, source material and the page code are not covered by it.

## Editing

The CSV files in `data/` are the source of truth. All four pages and the GeoJSON files are generated from them:

    python3 -I tools/build.py

French text for the data comes from `tools/i18n/fr.json` (English string to French); the build lists any string that has no translation yet. The map's interface lives in `tools/map.shell.en.html` and `tools/map.shell.fr.html`, and the timeline's in `tools/timeline.template.html` and `tools/timeline.template.fr.html`, so a change to an English interface file has to be repeated in the French one. Do not edit the `nc-2024-*.html` pages directly: the build overwrites them. The French text is a machine translation and has not been reviewed by a native speaker.
