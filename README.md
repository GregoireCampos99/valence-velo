# Valence Vélo

Explore bicycle infrastructure in Valence, Drôme. Filter the map by type or select “Axes à vérifier” to inspect roads that merit a closer look. Hover over a line for its name and length.

## Method

The bundled inventory measures 81.9 km of mapped lines. It clips ways to the commune and measures their geometry in Lambert-93. Coordinates in data.json are latitude then longitude. Each way receives at most one category, in priority order.

| Category | Selection | Approximate length |
|---|---|---|
| Pistes | Cycleway or track tag | 34.8 km |
| Bandes | Lane or opposite_lane tag | 36.3 km |
| Chemins | Path or footway explicitly designated for bicycles | 10.9 km |
| Axes à vérifier | Primary, secondary or tertiary ways with absent or negative main and side cycleway tags | 47.2 km |

The review layer is excluded from the inventory total. The classifier skips areas, private or prohibited access and bicycle=no or use_sidepath. A parallel path may exist even when a road lacks tags. Separate carriageways and parallel tracks can count more than once. Per-way lengths measure mapped geometry. They do not establish network continuity, safety, lane-km or the completed length of Cycléo. Future work includes matching parallel paths and field-checking candidate gaps before ranking investments.

## Run

Run `python -m http.server 8102 --bind 127.0.0.1` from this checkout and open http://127.0.0.1:8102/.

The static dashboard uses Leaflet from unpkg and CARTO basemap tiles, so the browser needs internet. No paid API or LLM is required. Serve only index.html, crashes.json and data.json if hosting publicly.

## Rebuild and test

Use Python 3.12. Download the [Drôme extract](https://download.openstreetmap.fr/extracts/europe/france/rhone_alpes/drome-latest.osm.pbf) outside the repository. The latest file changes over time. Review new counts and tests before replacing the snapshot.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python build.py /path/to/drome.osm.pbf
python -m unittest -v
```

Data prepared 12 December 2026. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [French government commune boundary, INSEE 26362](https://geo.api.gouv.fr/communes/26362?format=geojson&geometry=contour). Independent prototype.

## Bicycle-involved injury crashes

The independent overlay shows police-recorded injury crashes involving a bicycle or electrically assisted bicycle. Select one calendar year, the combined period or hide the overlay. Totals are citywide regardless of the infrastructure filter.

| Year | Distinct crashes | Mapped |
|---|---:|---:|
| 2023 | 5 | 5 |
| 2024 | 2 | 2 |
| 2025 | 4 | 4 |

Source: [ONISR annual BAAC files](https://www.data.gouv.fr/api/1/datasets/53698f4ca3a729239d2036df/), Licence Ouverte, retrieved 12 December 2026. The six source URLs are in sources.json. Rebuild from this checkout with the installed dependencies.

```sh
python - <<'PY'
import json
from urllib.request import urlretrieve
for name, url in json.load(open("sources.json")).items():
    urlretrieve(url, "/tmp/" + name)
PY
python crashes.py /tmp
python -m unittest -v
```

Within each year, join Caract and Vehicules on Num_Acc. Keep commune 26362 and vehicle codes 1 or 80. Each event counts once even when several bicycles are involved. Missing or out-of-bound coordinates contribute only to totals. The map shows centres of 250 m Lambert-93 cells, so marker positions are approximate. Only aggregate cell counts and centres ship with the dashboard.

All eleven events fall in different cells. The sample cannot establish recurring hotspots. Unreported incidents and property-only crashes are absent. Counts lack a cycling-volume denominator. The current OSM infrastructure may differ from conditions in the crash year, so do not infer risk, fault or infrastructure effects.
