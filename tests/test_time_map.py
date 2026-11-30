import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from concept_life.research_map import render_time_map_html  # noqa: E402

try:
    import m12_time_map
except ImportError:
    m12_time_map = None


def sample_payload() -> dict:
    return {
        "years": [2010, 2020],
        "layout": {"a": {"x": 0.2, "y": 0.3}, "b": {"x": 0.8, "y": 0.7}},
        "communities": [
            {"community": 0, "size": 2, "top_concepts": ["A", "B"]}
        ],
        "snapshots": {
            "2010": {
                "nodes": [
                    {
                        "id": "a",
                        "name": "Alpha",
                        "x": 0.2,
                        "y": 0.3,
                        "community": 0,
                        "stable": 0,
                        "size": 3,
                        "degree": 1,
                    }
                ],
                "links": [],
                "stats": {
                    "year": 2010,
                    "nodes": 1,
                    "edges": 0,
                    "communities": 1,
                    "modularity": 0.0,
                },
            },
            "2020": {
                "nodes": [
                    {
                        "id": "a",
                        "name": "Alpha",
                        "x": 0.2,
                        "y": 0.3,
                        "community": 0,
                        "stable": 0,
                        "size": 9,
                        "degree": 1,
                    },
                    {
                        "id": "b",
                        "name": "Beta",
                        "x": 0.8,
                        "y": 0.7,
                        "community": 0,
                        "stable": 0,
                        "size": 4,
                        "degree": 1,
                    },
                ],
                "links": [{"source": "a", "target": "b", "support": 5}],
                "stats": {
                    "year": 2020,
                    "nodes": 2,
                    "edges": 1,
                    "communities": 1,
                    "modularity": 0.0,
                },
            },
        },
    }


class TimeMapRenderTest(unittest.TestCase):
    def write_payload(self, payload: dict) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "snapshots.json"
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        return path

    def test_render_embeds_data_and_external_d3(self):
        payload = sample_payload()
        path = self.write_payload(payload)
        html = render_time_map_html(path)
        self.assertNotIn("__DATA_JSON__", html)
        self.assertIn('"years": [2010, 2020]', html)
        self.assertIn('<script src="d3.v7.min.js"></script>', html)
        self.assertIn("研究地图 · 时间", html)

    def test_render_can_inline_d3(self):
        path = self.write_payload(sample_payload())
        html = render_time_map_html(path, inline_d3=True)
        self.assertNotIn('<script src="d3.v7.min.js"></script>', html)
        self.assertIn("https://d3js.org v7.9.0", html)

    def test_preview_embeds_complete_endpoint_snapshots(self):
        payload = sample_payload()
        payload["years"].insert(1, 2015)
        payload["snapshots"]["2015"] = payload["snapshots"]["2010"]
        path = self.write_payload(payload)
        html = render_time_map_html(path, preview=True)
        embedded = html.split('<script id="graph-data" type="application/json">')[1].split("</script>", 1)[0]
        preview = json.loads(embedded)
        self.assertIn('data-mode="preview"', html)
        self.assertEqual(preview["years"], [2010, 2020])
        self.assertEqual(preview["layout"], payload["layout"])
        self.assertEqual(preview["snapshots"], {year: payload["snapshots"][year] for year in ("2010", "2020")})
        self.assertIn('"years": [2010, 2015, 2020]', render_time_map_html(path))

    def test_missing_keys_raise(self):
        path = self.write_payload({"years": [2010]})
        with self.assertRaises(ValueError):
            render_time_map_html(path)


@unittest.skipIf(m12_time_map is None, "crawl dependencies are not installed")
class SnapshotInputTest(unittest.TestCase):
    def test_load_map_nodes_reads_bom_csv(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "nodes.csv"
        path.write_text(
            "concept_id,name,community,total_count,betweenness,degree,x,y\n"
            "c1,Alpha,0,12,0.2,3,0.25,0.75\n",
            encoding="utf-8-sig",
        )
        nodes = m12_time_map.load_map_nodes(path)
        self.assertEqual(nodes["c1"]["name"], "Alpha")
        self.assertEqual(nodes["c1"]["community"], 0)
        self.assertAlmostEqual(nodes["c1"]["x"], 0.25)

    def test_load_papers_keeps_papers_with_candidate_concepts(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "papers.jsonl"
        rows = [
            {"year": 2010, "concepts": [{"id": "a"}, {"id": "b"}]},
            {"year": 2011, "concepts": [{"id": "a"}, {"id": "outside"}]},
            {"year": 2012, "concepts": [{"id": "a"}, {"id": "b"}, {"id": "c"}]},
            {"year": None, "concepts": [{"id": "a"}, {"id": "b"}]},
        ]
        path.write_text(
            "\n".join(json.dumps(row) for row in rows), encoding="utf-8"
        )
        papers = m12_time_map.load_papers(path, {"a", "b", "c"})
        self.assertEqual(len(papers), 3)
        self.assertEqual(papers[0], (2010, ["a", "b"]))
        self.assertEqual(papers[1], (2011, ["a"]))
        self.assertEqual(papers[2], (2012, ["a", "b", "c"]))


if __name__ == "__main__":
    unittest.main()
