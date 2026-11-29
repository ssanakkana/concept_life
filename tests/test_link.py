import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

try:
    import networkx as nx
    from concept_life.link import auc, average_precision, predictor_scores
except ImportError:
    nx = None


@unittest.skipIf(nx is None, "networkx is only installed in the uv environment")
class LinkTest(unittest.TestCase):
    def test_auc_perfect_and_reversed(self):
        self.assertAlmostEqual(auc([3, 2, 1], [1, 0, 0]), 1.0)
        self.assertAlmostEqual(auc([1, 2, 3], [1, 0, 0]), 0.0)

    def test_average_precision(self):
        self.assertAlmostEqual(
            average_precision([3, 1, 2], [0, 1, 1]), 7 / 12, places=4
        )

    def test_predictor_prefers_shared_neighbor(self):
        graph = nx.Graph()
        graph.add_edges_from([(0, 1), (1, 2), (0, 2), (3, 4)])
        scores = predictor_scores(graph, [(0, 2), (0, 3)], seed=1)
        self.assertGreater(scores["adamic_adar"][0], scores["adamic_adar"][1])
        self.assertGreater(
            scores["common_neighbors"][0], scores["common_neighbors"][1]
        )


if __name__ == "__main__":
    unittest.main()
