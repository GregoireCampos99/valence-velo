"""Aggregate ONISR bicycle-involved injury crashes into 250 m cells."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from pyproj import Transformer
from shapely.geometry import Point, shape

PROJECT = Transformer.from_crs(4326, 2154, always_xy=True)
CELL = 250


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f, delimiter=';')


def crash_ids(vehicles):
    return {v['Num_Acc'] for v in vehicles if v['catv'].strip().lstrip('0') in {'1', '80'}}


def summary(records, bikes, city):
    seen = set()
    cells = Counter()
    for row in records:
        key = row['Num_Acc']
        if row['com'] != '26362' or key not in bikes or key in seen:
            continue
        seen.add(key)
        try:
            lon, lat = (float(row[k].replace(',', '.')) for k in ('long', 'lat'))
        except ValueError:
            continue
        if city.covers(Point(lon, lat)):
            x, y = PROJECT.transform(lon, lat)
            cells[f'{int(x//CELL)},{int(y//CELL)}'] += 1
    return {'total': len(seen), 'cells': cells}


def build(folder):
    city = shape(json.loads(Path('valence.geojson').read_text())['geometry'])
    result = {}
    for year in range(2023, 2026):
        bikes = crash_ids(rows(folder/f'vehicules-{year}.csv'))
        result[year] = summary(rows(folder/f'caract-{year}.csv'), bikes, city)
    centres = {}
    for year in result.values():
        for key in year['cells']:
            x, y = map(int, key.split(','))
            lon, lat = PROJECT.transform((x+.5)*CELL, (y+.5)*CELL, direction='INVERSE')
            centres[key] = [lat, lon]
    return {'years': result, 'centres': centres}


if __name__ == '__main__':
    Path('crashes.json').write_text(json.dumps(build(Path(sys.argv[1])), indent=2))
