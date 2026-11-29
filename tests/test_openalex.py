import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from concept_life.openalex import load_openalex, parse_openalex_work  # noqa: E402

try:
    import crawl_openalex
except ImportError:
    crawl_openalex = None


def sample_work(work_id: str = "W123") -> dict:
    return {
        "id": f"https://openalex.org/{work_id}",
        "doi": "https://doi.org/10.1234/demo",
        "title": "A demo paper",
        "publication_year": 2020,
        "cited_by_count": 7,
        "concepts": [
            {
                "id": "https://openalex.org/C1",
                "display_name": "Computer science",
                "level": 0,
                "score": 0.9,
            },
            {
                "id": "https://openalex.org/C2",
                "display_name": "Reinforcement learning",
                "level": 2,
                "score": 0.8,
                "wikidata": "https://www.wikidata.org/wiki/Q123",
            },
        ],
        "topics": [
            {
                "domain": {"display_name": "Physical Sciences"},
                "field": {"display_name": "Computer Science"},
                "subfield": {"display_name": "Artificial Intelligence"},
            }
        ],
    }


class OpenAlexParseTest(unittest.TestCase):
    def test_parse_normalizes_ids_doi_and_source(self):
        paper = parse_openalex_work(sample_work())
        self.assertIsNotNone(paper)
        self.assertEqual(paper.id, "openalex:W123")
        self.assertEqual(paper.doi, "10.1234/demo")
        self.assertEqual(paper.source, "openalex")
        self.assertEqual([concept.name for concept in paper.concepts], ["Reinforcement learning"])
        self.assertEqual(paper.concepts[0].id, "openalex:C2")
        self.assertIn("Computer Science", paper.fields)

    def test_loader_deduplicates_across_pages(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        page = Path(directory.name) / "page.json"
        payload = {"results": [sample_work("W123"), sample_work("W123")]}
        page.write_text(json.dumps(payload), encoding="utf-8")
        papers = load_openalex(directory.name)
        self.assertEqual(len(papers), 1)
        self.assertEqual(papers[0].id, "openalex:W123")


@unittest.skipIf(crawl_openalex is None, "OpenAlex crawler dependencies are not installed")
class OpenAlexQuotaTest(unittest.TestCase):
    def test_parse_years(self):
        self.assertEqual(crawl_openalex.parse_years("2020-2022"), [2020, 2021, 2022])
        self.assertEqual(crawl_openalex.parse_years("2020,2022"), [2020, 2022])

    def test_quotas_are_proportional_and_capped(self):
        quotas = crawl_openalex.allocate_quotas({2000: 100, 2001: 300}, 200)
        self.assertEqual(sum(quotas.values()), 200)
        self.assertEqual(quotas[2000], 50)
        self.assertEqual(quotas[2001], 150)

    def test_quota_does_not_exceed_population(self):
        quotas = crawl_openalex.allocate_quotas({2000: 2, 2001: 1000}, 100)
        self.assertGreaterEqual(quotas[2000], 1)
        self.assertLessEqual(quotas[2000], 2)
        self.assertEqual(sum(quotas.values()), 100)


if __name__ == "__main__":
    unittest.main()
