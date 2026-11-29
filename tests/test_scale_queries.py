import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


class ScaleQueriesTest(unittest.TestCase):
    def load(self, name: str) -> dict[str, list[str]]:
        return json.loads((ROOT / "configs" / name).read_text(encoding="utf-8"))

    def test_scale_queries_have_no_casefold_duplicates(self):
        data = self.load("queries_scale.json")
        terms = [term for values in data.values() for term in values]
        self.assertEqual(len(terms), len({term.casefold() for term in terms}))

    def test_scale_queries_keep_every_base_query(self):
        base = self.load("queries.json")
        scale = self.load("queries_scale.json")
        for category, terms in base.items():
            self.assertEqual(scale[category], terms)
        self.assertIn("expansion", scale)
        self.assertGreater(len(scale["expansion"]), 100)

    def test_scale_query_count_is_stable(self):
        scale = self.load("queries_scale.json")
        self.assertEqual(sum(len(values) for values in scale.values()), 356)


if __name__ == "__main__":
    unittest.main()
