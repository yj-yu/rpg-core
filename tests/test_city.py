import gzip
import io
import json
from pathlib import Path
import tempfile
import unittest
from PIL import Image
from tools.prepare_city import prepare
from tools.fetch_dem import acquire, required_tiles

class CityTests(unittest.TestCase):
    def test_stage_and_dem(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            world = {"schemaVersion":1,"type":"neighborhood","id":"sample",
                     "name":{"ko":"테스트","en":"Test"},"origin":[127.5,36.61],
                     "bbox":[127.499,36.609,127.501,36.611]}
            (root/"world.json").write_text(json.dumps(world))
            xml = b'<osm version="0.6"><bounds minlon="127.49" minlat="36.60" maxlon="127.52" maxlat="36.63"/><node id="1" lon="127.5" lat="36.61"/><way id="2"><nd ref="1"/><tag k="highway" v="residential"/></way></osm>'
            (root/"raw.osm.gz").write_bytes(gzip.compress(xml))
            stage = root/"stage"
            result = prepare(root/"world.json",root/"raw.osm.gz",stage)
            self.assertEqual(result["counts"]["way"],1)
            self.assertEqual((stage/"data/raw/osm/t00.osm").read_bytes(),xml)
            with self.assertRaises(FileExistsError):
                prepare(root/"world.json",root/"raw.osm.gz",stage)
            # Synthetic fixture ONLY; not real terrain or an acquisition claim.
            buf = io.BytesIO()
            Image.new("RGB",(256,256),(128,100,0)).save(buf,format="PNG")
            out = acquire(stage,lambda url:buf.getvalue())
            self.assertEqual(len(out["tiles"]),len(required_tiles(world["bbox"])))
            self.assertEqual(out["status"],"complete")
            self.assertTrue((stage/"data/dem-provenance.json").exists())
            # Cached invalid tile must fail closed.
            (stage/"data/raw/dem"/out["tiles"][0]["file"]).write_bytes(b"bad")
            with self.assertRaises(Exception):
                acquire(stage)
            self.assertFalse((stage/"data/dem-provenance.json").exists())

    def test_invalid_bounds(self):
        with self.assertRaises(ValueError):
            required_tiles([1,2,0,3])
        with self.assertRaises(ValueError):
            required_tiles([-179,-84,179,84])

if __name__=="__main__":
    unittest.main()
