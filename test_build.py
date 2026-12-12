import json
import unittest
from pathlib import Path
from build import classify


class VeloTests(unittest.TestCase):
    def test_tags(self):
        self.assertEqual(classify({"highway":"primary"}), "review")
        self.assertEqual(classify({"highway":"secondary","cycleway:right":"lane"}), "lane")
        self.assertEqual(classify({"highway":"cycleway"}), "track")
        self.assertIsNone(classify({"highway":"primary","cycleway":"separate"}))
        self.assertIsNone(classify({"highway":"primary","bicycle":"no"}))

    def test_snapshot(self):
        data = json.loads(Path("data.json").read_text())
        self.assertEqual({row[0] for row in data}, {"shared","lane","track","review"})
        for _, _, length, coords in data:
            self.assertGreater(length, 0)
            self.assertGreaterEqual(len(coords), 2)
            self.assertTrue(all(44.88 < lat < 44.97 and 4.84 < lon < 4.99 for lat, lon in coords))
