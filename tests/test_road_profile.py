import copy,unittest
from tools.road_profile import profile,annotate,crossings
def road(kind="primary",**tags):
    return {"t":kind,"p":[[0,0],[111.3,0]],"road_evidence":{"status":"exact-geometry","osm_way":"1","tags":tags}}
class RoadProfileTests(unittest.TestCase):
    def test_width_lanes_and_side(self):
        p=profile(road(width="12.5 m",lanes="4",sidewalk="left",surface="asphalt"))
        self.assertEqual(p["width_m"],12.5);self.assertEqual(p["width_basis"],"osm-width-tag")
        self.assertEqual(p["lanes"],4);self.assertEqual(p["sidewalks"]["left"]["width_m"],2)
        self.assertEqual(p["sidewalks"]["right"]["width_m"],0)
    def test_defaults_not_evidence(self):
        p=profile(road());self.assertIsNone(p["lanes"]);self.assertEqual(p["width_basis"],"illustrative-road-class")
        self.assertEqual(p["direction"],"unknown");self.assertEqual(p["surface_basis"],"illustrative-surface")
        self.assertEqual(profile(road(lanes="2",width="bad"))["width_basis"],"estimated-from-tagged-lanes")
    def test_grade_and_explicit_no_sidewalk(self):
        self.assertFalse(profile(road(bridge="yes"))["detail"])
        self.assertFalse(profile(road(layer="-1"))["detail"])
        self.assertEqual(profile(road(sidewalk="separate"))["sidewalks"]["left"]["width_m"],0)
        self.assertEqual(profile(road(sidewalk="yes"))["sidewalks"]["right"]["width_m"],0)
    def test_crossing_exact_and_no_guess(self):
        d={"origin":[0,0],"bounds":[-5,-5,150,5],"r":[road()]}
        old=copy.deepcopy(d["r"][0]);nodes={"a":((0,0),{}),"b":((.0005,0),{"highway":"crossing","crossing:markings":"zebra"}),"c":((.001,0),{})}
        r=annotate(d,nodes,{"1":["a","b","c"]})
        self.assertEqual(r["marked_unique_crossings"],1);self.assertEqual(d["roadCrossings"][0]["osm_node"],"b")
        self.assertEqual(d["r"][0]["p"],old["p"]);self.assertEqual(d["r"][0]["road_evidence"],old["road_evidence"])
        nodes["b"][1]["crossing:markings"]="no";self.assertFalse(crossings(d,nodes,{"1":["a","b","c"]})[0]["render"])

    def test_directional_counts_and_oneway(self):
        p=profile(road(**{"lanes:forward":"2","lanes:backward":"3","lanes:both_ways":"1"}))
        self.assertEqual(p["effective_lanes"],6);self.assertEqual(p["visual_lanes"],6);self.assertEqual(p["shared_lanes"],1)
        self.assertEqual(p["lane_basis"],"osm-directional-lanes")
        p=profile(road(oneway="yes"));self.assertEqual(p["visual_lanes"],2);self.assertIsNone(p["effective_lanes"])
        p=profile(road(lanes="4",**{"lanes:forward":"2","lanes:backward":"3"}));self.assertTrue(p["lane_conflict"])
        p=profile(road(oneway="-1",**{"lanes:backward":"3"}));self.assertEqual(p["effective_lanes"],3)
