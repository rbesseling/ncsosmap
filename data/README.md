# Dataset: New Caledonia 2024 unrest

Sites damaged, barricades, deaths and arrests during the unrest that began in New Caledonia on 13 May 2024, compiled from public sources. This folder is the source of truth: the map and timeline pages are generated from it.

It is independent open-source research, not an official record. It is incomplete (about 2,500 buildings were reported damaged; a few hundred are listed here) and may contain errors.

## Files

| File | Rows | What one row is |
|---|---|---|
| `buildings.csv` | 409 | A damaged building, business or site |
| `barricades.csv` | 94 | A barricade or barricade area |
| `deaths.csv` | 13 | A place where one or more people died |
| `arrests.csv` | 9 | An arrest total for a zone, or an arrest event at a place |
| `neighbourhood_counts.csv` | 44 | A neighbourhood, with the number of establishments on the government's riot-unemployment list |
| `undamaged_sites.csv` | 2 | A site checked and found not damaged |
| `sources.csv`, `source_groups.csv` | 232 links | The sources consulted, by group |
| `costs.csv` | 3 | Headline cost estimates, in billions of CFP francs |
| `press_reports.csv` | 294 | One dated press report about one site, in English and French, with its source link |
| `photos.csv` | 191 | One press photo of one record: where it is published, its credit and a description |
| `geojson/*.geojson` | | The same tables as map layers, generated, with French text added as `name_fr`, `place_fr`, `note_fr`, `source_fr` |

CSV files are UTF-8 with a byte-order mark, comma-separated, one header row. Coordinates are WGS 84 decimal degrees. Dates are ISO 8601 (`2024-05-14`); an empty date means unknown.

## Identifiers

Every row has a permanent `id` (`BLD-0001`, `BAR-001`, `DTH-01`, `ARR-01`, `NBH-01`, `UND-01`). IDs are never reused or renumbered: a new row takes the next number, and a removed row leaves a gap. Cite rows by ID.

## Columns

Common to most tables:

| Column | Meaning |
|---|---|
| `name`, `place` | What and where, in English. French and local proper names are kept as they are |
| `lat`, `lon` | Position of the marker |
| `exact` | `1` the marker is at the site itself; `0` it is placed on the street, in the neighbourhood or at a nearby landmark (the note says which) |
| `note` | What is known, how it is known, and how the position was chosen |
| `source` | Short source names, separated by ` / `; the full references are in `sources.csv` |

`buildings.csv`

| Column | Values |
|---|---|
| `status` | `b` burned or destroyed; `p` partly burned or damaged; `o` ruin tagged in OpenStreetMap, cause not verified |
| `type` | `retail`, `industry`, `public`, `school`, `culture` (includes sport), `worship`, `other` (includes homes) |
| `date` | Date of the damage, where known |
| `date_approx` | `1` the date is approximate or rests on a single unconfirmed source; `0` it is reported precisely |

`barricades.csv`

| Column | Values |
|---|---|
| `holder` | `p` protesters or independence activists; `r` residents' groups; `u` not stated |
| `first_reported`, `last_reported` | First and last dates the barricade is reported in place; `last_reported` empty means not known |

`deaths.csv`: `kind` is `k` for one of the 14 people killed by gunfire, `i` for an indirect death. A row can cover two people killed at the same place.

`arrests.csv`: `kind` is `z` for a running total over a police or gendarmerie zone, `e` for an event at a place. `count` is text because some totals are given as "more than 130".

`neighbourhood_counts.csv`: `n_75_100` and `n_50_75` are the numbers of establishments listed with premises 75–100% and 50–75% damaged. `establishments` holds their names, separated by ` | `. `n_sole_traders` counts sole traders whose personal names are left out. The marker is the centre of the neighbourhood.

## Known limits

- Dates: more than half of the dated buildings carry an approximate date, and many are filed under 14 May, the first full day.
- Positions: where `exact` is `0` the marker is not at the building.
- Single-source rows: entries whose only source is the crowdsourced Facebook list say so in the note.
- Names: private individuals and sole traders are not named. The names of the people killed are those published by the press.
- Photos shown on the map are loaded from publishers' sites and are not part of this dataset.

## Provenance and reuse

Sources include press reports, official publications, the New Caledonia government's open data, the business register (RIDET), published books, public Facebook posts, OpenStreetMap, and point data of burned buildings from a published study (Oedin et al. 2025, Ambio), supplied by its authors; rows it supports carry `Ambio (2025)` in `source`. Many positions were taken from OpenStreetMap (© OpenStreetMap contributors, ODbL).

The dataset is licensed under the Open Database License (ODbL) v1.0: you may copy, adapt and share it if you credit the source and release adapted versions under the same licence. See [LICENSE.md](LICENSE.md) for the notice, what it does not cover (photos, source material, code) and the third-party terms.

Suggested credit: New Caledonia 2024 unrest dataset, https://github.com/rbesseling/ncsosmap, ODbL 1.0.

## Editing

Edit the CSV files (a spreadsheet works; keep the header row and save as UTF-8 CSV), then run:

    python3 -I tools/build.py

This regenerates the four pages and the GeoJSON files. New English text needs a French translation in `tools/i18n/fr.json`; the build lists what is missing.

`press_reports.csv`: `record_id` and `name` point to a row of `buildings.csv`. `date` is the date of the event, as `YYYY-MM-DD`, `YYYY-MM` or `YYYY` when the source is no more precise. `report_en` and `report_fr` are our own summaries of what the source reported, not quotations. Where sources disagree, each row keeps its own source's version.

`photos.csv`: links only. The photos belong to their publishers and photographers and are not part of this dataset or covered by its licence. `role` is `main` for the photo shown on the map and `more` for the further photos in the site's detail view. `credit` is the credit as published; `source_page` is the article the photo appears in; `published_on` and the descriptions (ours, not the publisher's caption) are filled for the `more` photos.

Both files are written by `tools/build.py` from `tools/media.json` and `tools/site_extra.json`; edit those, not the CSV files.
