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

The review layer is excluded from the inventory total. The classifier skips areas, private or prohibited access and bicycle=no or use_sidepath. A parallel path may exist even when a road lacks tags. Separate carriageways and parallel tracks can count more than once. Per-way lengths measure mapped geometry. They do not establish network continuity, safety, lane-km or the completed length of Cycléo. Check parallel paths and field conditions before using the screening results.

## Run

Run `python -m http.server 8102 --bind 127.0.0.1` from this checkout and open http://127.0.0.1:8102/.

The static dashboard uses Leaflet from unpkg and OpenStreetMap standard basemap tiles, so the browser needs internet. No paid API or LLM is required. Serve only index.html, valence.geojson, live.js, tracking.js, bikes.js, scenario.js, connectivity.json, crashes.json and data.json if hosting publicly.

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

## Connectivity and investment screening

Select **Continuité et investissements** and choose a maximum length. Click a ranked item to inspect its corridor. Green and blue show the two largest existing components. Orange highlights selected proposals and purple shows alternatives. The inventory and injury overlay remain available separately.

The current graph contains 107 connected groups of mapped facilities. Its largest group spans 18.6 km. The screen finds 48 potential links. A 250 m allowance selects seven links totalling 228.8 m, leaving 100 groups and a simulated largest group of 25.4 km.

### How candidates are selected

1. Split mapped tracks, lanes and designated shared paths at their stored vertices. Join identical coordinates in an undirected graph. A crossing without a shared vertex remains separate. Duplicate edges count once for connectivity, so totals can differ from the inventory.
2. Build a second graph from the review layer. Follow these actual road geometries between vertices shared with different facility groups, stopping at 500 m. Reject paths passing through another shared vertex. Keep the shortest qualifying path per pair and omit pairs whose shortest link is under 20 m.
3. Rank by the length of the smaller existing group divided by proposed metres. For example, the first candidate on Avenue Victor Hugo spans about 33 m and could connect a 2.2 km group to a larger one. This ratio measures connectivity leverage only.
4. In that fixed order, take links that fit the remaining allowance and join still-distinct groups. Merge their lengths and add the proposed length. Skip cycles. The planner charges each selected path in full even if corridors overlap. This greedy scenario does not guarantee an optimal portfolio.

These are possible breaks in mapped facilities. They may reflect tagging, grade separation, different sides of the road, legal restrictions or an existing parallel route. Other streets are outside the search. Verify junctions, demand, right of way, construction costs and accessibility on site. Metres are a planning constraint, not a euro estimate. The score excludes crash data because the sample lacks exposure denominators.

### Rebuild

After regenerating data.json from the Drôme extract, use the Python environment above and Node.js 18+.

```sh
python connectivity.py
python -m unittest
node test_scenario.js
```

Publish connectivity.json with the exact data.json used to create it. Group assignments follow the inventory row order. Tests cover grade-separated crossing geometry, unique component pairs, reproducibility, cycle skipping and the length constraint.

## Live Libélo stations

Open `/#live` or choose the live bike view. Search by station and select a result to see bikes, free docks and two nearby alternatives by straight-line distance. Full stations suggest places to return a bike. Green means three or more bikes, orange one or two, red zero and grey unknown or unavailable.

Valence Romans Mobilités supplies GBFS [station details](https://valence.publicbikesystem.net/customer/gbfs/v2/en/station_information) and [availability](https://valence.publicbikesystem.net/customer/gbfs/v2/en/station_status). Only stations within Valence are shown. The total sums rental-enabled stations with reports less than five minutes old at refresh. Partial coverage can undercount bikes. Metadata is cached for at least one hour and refreshes respect the feed TTL.

The live view checks every 30 seconds while visible. Times use Europe/Paris. On a failed refresh, the last recent feed is flagged until it expires. A dash indicates unavailable data.
