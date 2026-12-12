"""Inventory tagged cycling corridors within the Valence boundary."""
import json
import sys
from pathlib import Path

import osmium as osm
from pyproj import Transformer
from shapely import get_parts
from shapely.geometry import LineString, shape
from shapely.ops import transform

PROJECT = Transformer.from_crs(4326, 2154, always_xy=True)


def classify(tags):
    road = tags.get("highway")
    if tags.get("area") == "yes" or tags.get("access") in ("private", "no"):
        return None
    if tags.get("bicycle") in ("no", "use_sidepath"):
        return None
    values = {tags.get(k) for k in ("cycleway", "cycleway:left", "cycleway:right", "cycleway:both")}
    if road == "cycleway" or "track" in values:
        return "track"
    if "lane" in values or "opposite_lane" in values:
        return "lane"
    if road in ("path", "footway") and tags.get("bicycle") == "designated":
        return "shared"
    if road in ("primary", "secondary", "tertiary") and values <= {None, "no"}:
        return "review"
    return None


def build(source):
    city = shape(json.loads(Path("valence.geojson").read_text())["geometry"])
    records = []
    ways = osm.FileProcessor(source).with_locations().with_filter(osm.filter.KeyFilter("highway"))
    for way in ways:
        if not way.is_way():
            continue
        kind = classify(way.tags)
        if not kind or len(way.nodes) < 2 or not all(n.location.valid() for n in way.nodes):
            continue
        line = LineString([(n.lon, n.lat) for n in way.nodes])
        if not city.intersects(line):
            continue
        for part in get_parts(line.intersection(city)):
            if part.geom_type != "LineString" or part.length == 0:
                continue
            records.append([kind, way.tags.get("name", f"OSM {way.id}"),
                            round(transform(PROJECT.transform, part).length, 2),
                            [[y, x] for x, y in part.coords]])
    return records


if __name__ == "__main__":
    Path("data.json").write_text(json.dumps(build(sys.argv[1]), ensure_ascii=False))
