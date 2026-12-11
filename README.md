# New Caledonia 2024 unrest: damage map

An interactive map and timeline of the buildings damaged, the barricades and the deaths during the unrest that began in New Caledonia in May 2024.

- Accueil (français, default): https://rbesseling.github.io/ncsosmap/
- Carte: https://rbesseling.github.io/ncsosmap/fr/carte/
- Chronologie: https://rbesseling.github.io/ncsosmap/fr/chronologie/
- Home (English): https://rbesseling.github.io/ncsosmap/en/
- Map: https://rbesseling.github.io/ncsosmap/en/map/
- Timeline: https://rbesseling.github.io/ncsosmap/en/timeline/

Each language also has a Data page and an About page (method, sources, limits). Sources are listed in the map's Sources tab. Photos are loaded from the publishers' own sites and remain their property.

## Data

The dataset is in [`data/`](data/) as CSV files, with GeoJSON copies in `data/geojson/`. Every record has a permanent ID. See [`data/README.md`](data/README.md) for the columns, codes and limits. The dataset is licensed under the [ODbL 1.0](data/LICENSE.md); photos, source material and the page code are not covered by it.

## Editing

The CSV files in `data/` are the source of truth. Every page under `fr/` and `en/` and the GeoJSON files are generated from them:

    python3 -I tools/build.py

- Site frame (top bar, footer, addresses, share tags): `tools/frame.py`, styled by `assets/site.css`.
- Home, Data and About text: `tools/pages/<page>.<lang>.html`.
- Map interface: `tools/map.shell.en.html` and `tools/map.shell.fr.html`. Timeline: `tools/timeline.template.html` and `tools/timeline.template.fr.html`. A change to an English file has to be repeated in the French one.
- French text for the data: `tools/i18n/fr.json` (English string to French); the build lists any string that has no translation yet.

Do not edit the pages under `fr/` and `en/` directly: the build overwrites them. The four `nc-2024-*.html` files at the root are the original single-file pages, frozen as they were on 11 December 2026 and kept as a backup: the build does not touch them, and their data is not updated. The French text is a machine translation and has not been reviewed by a native speaker.

## Photo backup

The photos shown on the site belong to their publishers and are not stored in this repository. `python3 -I tools/backup_photos.py "<folder>"` saves a private copy of each one, with an index of its source, credit and checksum, to a folder of your choice outside the repository.
