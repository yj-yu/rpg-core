import json
from pathlib import Path
import tempfile
import unittest
from tools.classify_city import annotate, apply, classify, number

class ClassificationTests(unittest.TestCase):
    def test_tags_not_names(self):
        self.assertEqual(classify({"building":"apartments"}),"apartments")
        self.assertEqual(classify({"building":"yes","amenity":"school"}),"education")
        self.assertEqual(classify({"building":"yes","name":"Library"}),"other")
        self.assertEqual(classify({"building":"yes","shop":"convenience"}),"commercial")

    def test_height_units_and_defaults(self):
        self.assertAlmostEqual(number("30 ft",True),9.144)
        self.assertIsNone(number("12-15 m",True))
        self.assertIsNone(number("1;2",True))
        self.assertIsNone(number("-3",True))
        self.assertIsNone(number("12 ft"))
        b = annotate({"osm":1,"p":[[1,2],[3,4],[5,6]]},{"building":"apartments","height":"30 ft","building:levels":"3"})
        self.assertEqual((b["hs"],b["h"],b["fl"]),("height",9.14,3))
        b = annotate({"osm":2},{"building":"apartments","building:levels":"12"})
        self.assertEqual((b["hs"],b["h"],b["fl"]),("levels",36,12))
        b = annotate({"osm":3},{"building":"apartments"})
        self.assertEqual(b["hs"],"default")
        self.assertEqual(b["city_evidence"]["height_basis"],"illustrative-default")

    def test_exact_id_and_geometry_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            raw=root/"data/raw/osm"
            raw.mkdir(parents=True)
            (raw/"t00.osm").write_text('<osm><way id="7"><tag k="building" v="house"/></way></osm>')
            geom={"b":[{"osm":7,"p":[[0,0],[1,0],[0,1]],"c":[0.3,0.3]},{"p":[[0,0],[1,0],[0,1]]}],"r":[1],"hm":{"v":[2]}}
            (root/"campus.json").write_text(json.dumps(geom))
            out=apply(root)
            got=json.loads((root/"campus.json").read_text())
            self.assertEqual(out["kinds"],{"house":1,"other":1})
            self.assertEqual(got["b"][0]["p"],geom["b"][0]["p"])
            self.assertEqual(got["hm"],geom["hm"])
            self.assertEqual(got["r"],geom["r"])
            geom["b"][0]["osm"]=8
            (root/"campus.json").write_text(json.dumps(geom))
            with self.assertRaises(ValueError):
                apply(root)

if __name__=="__main__":
    unittest.main()
