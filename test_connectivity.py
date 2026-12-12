import json
from pathlib import Path
import unittest
from connectivity import analyse


class NetworkTests(unittest.TestCase):
    def test_crossing_without_shared_vertex(self):
        rows = [['track', 'a', 0, [[44.92,4.88],[44.92,4.89]]],
                ['lane', 'b', 0, [[44.91,4.885],[44.93,4.885]]]]
        self.assertEqual(len(analyse(rows)['lengths']), 2)

    def test_rebuild(self):
        records = json.loads(Path('data.json').read_text())
        plan = json.loads(Path('connectivity.json').read_text())
        self.assertEqual(json.loads(json.dumps(analyse(records))), plan)
        self.assertEqual(len(plan['lengths']), 107)
        self.assertEqual(len(plan['links']), 48)
        pairs = set()
        for link in plan['links']:
            a, b = link['pair']
            self.assertLess(a, b)
            self.assertTrue(20 <= link['metres'] <= 500)
            self.assertNotIn((a,b), pairs)
            pairs.add((a,b))
