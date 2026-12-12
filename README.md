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

The static dashboard uses Leaflet from unpkg and CARTO basemap tiles, so the browser needs internet. No paid API or LLM is required. Serve only index.html and data.json if hosting publicly.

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
