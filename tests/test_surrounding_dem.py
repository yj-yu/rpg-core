import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from surrounding_dem import axis,extend_grid
class SurroundingTests(unittest.TestCase):
    def test_boundary_preserved(self):
        d={"bounds":[-10,-10,10,10],"origin":[127,36],"hm":{"n":3,"v":[10,11,12,13,14,15,16,17,18]}}
        g=extend_grid(d,lambda lon,lat:30,outer=2)
        self.assertEqual(len(g["x"]),7);self.assertEqual(len(g["v"]),49)
        self.assertEqual([g["v"][(j+2)*7+i+2] for j in range(3) for i in range(3)],d["hm"]["v"])
        self.assertEqual(g["v"][0],30)
        self.assertEqual(g["v"][7+2],20)
    def test_axis_sorted(self):
        a=axis(-10,10,5)
        self.assertEqual(a,sorted(set(a)))
        self.assertEqual(a[32:37],[-10,-5,0,5,10])
