import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_life.evolution import jaccard, match_communities  # noqa: E402


class EvolutionTest(unittest.TestCase):
    def test_jaccard(self):
        self.assertAlmostEqual(jaccard({"a", "b"}, {"b", "c"}), 1 / 3)
        self.assertEqual(jaccard(set(), set()), 0.0)

    def test_merge_and_split(self):
        previous = [{"a", "b", "c"}, {"d", "e"}]
        current = [{"a", "b", "c", "d"}, {"e"}]
        previous_events, current_events, _pairs = match_communities(
            previous, current, threshold=0.2
        )
        by_previous = {event["community"]: event for event in previous_events}
        by_current = {event["community"]: event for event in current_events}
        self.assertEqual(by_previous[0]["event"], "continuation")
        self.assertEqual(by_previous[1]["event"], "split")
        self.assertEqual(by_previous[1]["matched"], [0, 1])
        self.assertEqual(by_current[0]["event"], "merge")
        self.assertEqual(by_current[0]["matched"], [0, 1])
        self.assertEqual(by_current[1]["event"], "continuation")

    def test_birth_and_death(self):
        previous_events, current_events, _pairs = match_communities(
            [{"a"}], [{"b"}], threshold=0.2
        )
        self.assertEqual(previous_events[0]["event"], "death")
        self.assertEqual(current_events[0]["event"], "birth")


if __name__ == "__main__":
    unittest.main()
