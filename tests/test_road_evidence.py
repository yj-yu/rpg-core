import copy
import unittest
from tools.road_evidence import annotate

class RoadEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.nodes = {"1": (0, 0), "2": (.001, 0), "3": (.001, .001)}
        self.ways = {"10": (["1", "2"], {"highway": "residential", "bridge": "yes",
                                        "layer": "1", "oneway": "yes", "width": "6 m"}),
                     "20": (["2", "3"], {"waterway": "stream"})}
        self.data = {"origin": [0, 0], "r": [
            {"t": "residential", "n": None, "p": [[0, 0], [111.3, 0]], "tu": 0},
            {"t": "waterway", "n": None, "p": [[111.3, 0], [111.3, -110.6]], "tu": 0}]}

    def test_exact_and_preserve_original(self):
        old = copy.deepcopy(self.data)
        result = annotate(self.data, self.nodes, self.ways)
        self.assertEqual(result["matches"], {"exact-geometry": 2})
        e = self.data["r"][0].pop("road_evidence")
        self.assertEqual(e["osm_way"], "10")
        self.assertEqual(e["tags"]["bridge"], "yes")
        self.assertEqual(e["tags"]["width"], "6 m")
        self.assertNotIn("lanes", e["tags"])
        self.data["r"][1].pop("road_evidence")
        self.assertEqual(self.data, old)

    def test_ambiguous_not_guessed(self):
        self.ways["11"] = self.ways["10"]
        annotate(self.data, self.nodes, self.ways)
        self.assertEqual(self.data["r"][0]["road_evidence"], {"status": "ambiguous"})

    def test_missing_and_reverse_not_guessed(self):
        self.data["r"][0]["p"].reverse()
        annotate(self.data, self.nodes, self.ways)
        self.assertEqual(self.data["r"][0]["road_evidence"], {"status": "unmatched"})
        self.data["r"][0]["p"].reverse()
        self.ways["10"][0].append("missing")
        annotate(self.data, self.nodes, self.ways)
        self.assertEqual(self.data["r"][0]["road_evidence"], {"status": "incomplete-source"})

if __name__ == "__main__":
    unittest.main()
