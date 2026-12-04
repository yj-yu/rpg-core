import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from apply_height_evidence import apply
def b(key):
    return {"osm":key,"k":"apartments","hs":"default","fl":5,"h":15,"p":[[0,0],[20,0],[20,20],[0,20]],"city_evidence":{"height_basis":"illustrative-default"}}
class HeightTests(unittest.TestCase):
    def test_distinguish_evidence(self):
        d={"b":[b(123),b(456)]};p={"buildings":[{"osm_way":123,"kind":"apartments","floors":15,"sources":["source"],"match_source":"match"}],"apartment_visual_default":{"min_footprint_m2":180,"floors":15,"floor_to_floor_m":3,"basis":"illustrative"}}
        r=apply(d,p);self.assertEqual(d["b"][0]["hs"],"levels");self.assertEqual(d["b"][1]["hs"],"default");self.assertEqual(r["counts"]["reviewed_floor_records"],1)
    def test_missing_id(self):
        with self.assertRaises(ValueError):apply({"b":[b(1)]},{"buildings":[{"osm_way":2}]})
