import json
import unittest
from pathlib import Path
from shapely.geometry import box
from crashes import crash_ids, summary


class CrashTests(unittest.TestCase):
    def test_vehicle_categories(self):
        rows = [{'Num_Acc': key, 'catv': kind} for key, kind in
                [('a','01'), ('a','80'), ('b','7'), ('c','1'), ('d','80')]]
        self.assertEqual(crash_ids(rows), {'a','c','d'})

    def test_location_and_duplicates(self):
        base = dict(com='26362', lat='44,93', long='4,9', Num_Acc='a')
        rows = [base, base, dict(base, Num_Acc='b', lat=''), dict(base, Num_Acc='c', com='26058'),
                dict(base, Num_Acc='d', lat='0'), dict(base, Num_Acc='e')]
        result = summary(rows, set('abcd'), box(4,44,5,45))
        self.assertEqual(result['total'], 3)
        self.assertEqual(sum(result['cells'].values()), 1)

    def test_annual_counts(self):
        data = json.loads(Path('crashes.json').read_text())
        for y, count in [('2023',5),('2024',2),('2025',4)]:
            year = data['years'][y]
            self.assertEqual(year['total'], count)
            self.assertEqual(sum(year['cells'].values()), count)
            self.assertTrue(set(year['cells']) <= data['centres'].keys())
