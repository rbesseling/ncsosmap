# New Caledonia 2024 unrest: damage map

An interactive map and timeline of the buildings damaged, the barricades and the deaths during the unrest that began in New Caledonia in May 2024.

- Carte (français, default): https://rbesseling.github.io/ncsosmap/
- Chronologie (français): https://rbesseling.github.io/ncsosmap/nc-2024-timeline.fr.html
- Map (English): https://rbesseling.github.io/ncsosmap/nc-2024-damage-map.html
- Timeline (English): https://rbesseling.github.io/ncsosmap/nc-2024-timeline.html

Each page is a single self-contained HTML file. Sources are listed in the map's Sources tab. Photos are loaded from the publishers' own sites and remain their property.

## Editing

`nc-2024-damage-map.html` is the master file and holds all the data. The other three pages are generated:

    python3 -I tools/build.py

This rebuilds the English timeline and both French pages. French text for the data comes from `tools/i18n/fr.json` (English string to French); the build lists any string that has no translation yet. The French interface lives in `tools/map.shell.fr.html` and `tools/timeline.template.fr.html`, so a change to the English interface has to be repeated there. The French text is a machine translation and has not been reviewed by a native speaker.
