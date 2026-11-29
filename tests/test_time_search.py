import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_life.time_search import (  # noqa: E402
    build_era_graph,
    find_concept,
    pmi,
    top_neighbors,
)


class TimeSearchTest(unittest.TestCase):
    def test_pmi_positive_for_associated_pair(self):
        self.assertGreater(pmi(10, 20, 20, 100), 0.0)
        self.assertAlmostEqual(pmi(4, 20, 20, 100), 0.0, places=6)

    def test_top_neighbors_ranks_stronger_pair(self):
        support = {("a", "b"): 10, ("a", "c"): 3}
        counts = {"a": 20, "b": 20, "c": 20}
        rows = top_neighbors(
            "a", support, counts, 100, {"a": "A", "b": "B", "c": "C"}, top_k=2
        )
        self.assertEqual(rows[0]["name"], "B")
        self.assertGreater(rows[0]["pmi"], rows[1]["pmi"])

    def test_find_concept_is_exact_or_none(self):
        names = {"1": "Deep learning", "2": "Deep belief network"}
        self.assertEqual(find_concept("deep learning", names), "1")
        self.assertIsNone(find_concept("machine learning", names))

    def test_build_era_graph_filters_by_year_and_support(self):
        papers = [
            (2009, ["a", "b"]),
            (2010, ["a", "b"]),
            (2010, ["a", "c"]),
            (2012, ["a", "b"]),
        ]
        support, counts = build_era_graph(papers, 2009, 2010, min_support=2)
        self.assertEqual(support[("a", "b")], 2)
        self.assertNotIn(("a", "c"), support)
        self.assertEqual(counts["a"], 3)


if __name__ == "__main__":
    unittest.main()
