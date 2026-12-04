import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from city_shops import associate,floor_status
def building(x=0,kind="commercial"):
    return {"osm":1,"k":kind,"p":[[x-10,-10],[x+10,-10],[x+10,10],[x-10,10]]}
def shop(floor="unknown",lon=127):
    return {"id":"osm-node-1","source":"osm","name":"Example shop","named":True,"coordinates":[lon,36],"floor":floor}
class ShopTests(unittest.TestCase):
    def test_unique_match(self):
        r=associate([shop()],{"origin":[127,36],"b":[building()]})[0]
        self.assertEqual(r["match"],"unique-footprint");self.assertTrue(r["frontage_candidate"])
    def test_ambiguous_or_residential(self):
        r=associate([shop()],{"origin":[127,36],"b":[building(),building()]})[0]
        self.assertEqual(r["match"],"ambiguous");self.assertFalse(r["frontage_candidate"])
        r=associate([shop()],{"origin":[127,36],"b":[building(kind="apartments")]})[0]
        self.assertFalse(r["frontage_candidate"])
    def test_upper_floor(self):
        self.assertEqual(floor_status("지하1층"),"non-ground");self.assertEqual(floor_status("1층"),"ground-reported")
        self.assertFalse(associate([shop("non-ground")],{"origin":[127,36],"b":[building()]})[0]["frontage_candidate"])
    def test_unmatched(self):
        r=associate([shop(lon=127.01)],{"origin":[127,36],"b":[building()]})[0]
        self.assertEqual(r["match"],"unmatched");self.assertIsNone(r["building_index"])
