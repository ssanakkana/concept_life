import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_life.workbench import Question, resolve_question  # noqa: E402


class WorkbenchQuestionTests(unittest.TestCase):
    transformer = ("t", "Transformer")
    translation = ("mt", "Machine translation")
    options = [transformer, translation, ("tr", "Translation")]

    def test_event_uses_explicit_or_current_concept(self):
        expected = Question(self.transformer, "event", "burst", (2019,))
        self.assertEqual(resolve_question("Transformer 为什么在 2019 年爆发？", self.options, self.translation), expected)
        self.assertEqual(resolve_question("为什么 2019 年爆发？", self.options, self.transformer), expected)

    def test_plain_language_for_burst_uses_current_concept(self):
        self.assertEqual(
            resolve_question("它是哪年突然火起来的？", self.options, self.transformer),
            Question(self.transformer, "event", "burst"),
        )

    def test_longer_name_wins_and_requested_years_keep_order(self):
        self.assertEqual(
            resolve_question("Machine translation 在 2020 和 2015 的扩展词", self.options, self.transformer),
            Question(self.translation, "time", years=(2020, 2015)),
        )

    def test_unknown_or_multiple_concepts_do_not_switch_to_current(self):
        for query in ("知识宇宙 为什么爆发？", "Unlisted 什么时候出现？", "Transformer 和 Machine translation"):
            with self.subTest(query=query), self.assertRaises(ValueError):
                resolve_question(query, self.options, self.transformer)
