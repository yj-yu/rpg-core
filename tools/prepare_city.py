"""Stage existing, provenance-preserving OSM data for the copied city engine.

Usage: python3 tools/prepare_city.py WORLD.json SOURCE.osm.gz NEW_STAGE_DIR
Does not download anything, run the engine, change an existing world, or invent elevations.
"""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET

def prepare(world_path, source_path, destination):
    world_path, source_path, destination = map(Path, (world_path, source_path, destination))
    world = json.loads(world_path.read_text(encoding="utf-8"))
    if world.get("schemaVersion") != 1 or world.get("type") not in ("city", "neighborhood"):
        raise ValueError("A version-1 city/neighborhood manifest is required")
    if not re.fullmatch(r"[a-z0-9-]{2,24}", world.get("id", "")):
        raise ValueError("Invalid world id")
    origin, bbox = world["origin"], world["bbox"]
    if (not isinstance(origin, list) or len(origin) != 2 or
        not isinstance(bbox, list) or len(bbox) != 4 or
        not all(type(x) in (float, int) and math.isfinite(x) for x in origin + bbox)):
        raise ValueError("Invalid coordinates")
    w, s, e, n = bbox
    if not (-180 <= w < e <= 180 and -85 <= s < n <= 85 and w <= origin[0] <= e and s <= origin[1] <= n):
        raise ValueError("Invalid bounds")
    if destination.exists():
        raise FileExistsError("Choose a new staging directory; never overwrite an existing world")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        stage = Path(temp) / "stage"
        raw = stage / "data" / "raw" / "osm"
        raw.mkdir(parents=True)
        (stage / "tools").mkdir()
        xml = raw / "t00.osm"
        with gzip.open(source_path, "rb") as src, xml.open("wb") as out:
            shutil.copyfileobj(src, out)
        counts = {"node": 0, "way": 0, "relation": 0}
        bounds = None
        events = ET.iterparse(xml, events=("start", "end"))
        first, root = next(events)
        if first != "start" or root.tag != "osm":
            raise ValueError("Expected OSM XML")
        for event, elem in events:
            if event != "end":
                continue
            if elem.tag == "bounds":
                bounds = [float(elem.attrib[k]) for k in ("minlon", "minlat", "maxlon", "maxlat")]
            if elem.tag in counts:
                counts[elem.tag] += 1
                elem.clear()
        if not counts["node"] or not counts["way"]:
            raise ValueError("Source contains no usable OSM geometry")
        if bounds and not (bounds[0] <= w and bounds[1] <= s and bounds[2] >= e and bounds[3] >= n):
            raise ValueError("OSM source bounds do not cover world bounds")
        site = {"name": world["name"]["ko"], "name_en": world["name"]["en"],
                "origin": origin, "bbox": bbox, "tiles": [1, 1],
                "campus_way": None, "campus_relation": None,
                "kinds": [["library", "도서관|library"], ["food", "식당|카페|restaurant|cafe"],
                          ["admin", "시청|구청|행정복지센터|city hall"],
                          ["club", "문화관|체육관|community center"]], "overrides": {}}
        digest = hashlib.sha256()
        with xml.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
        evidence = {"world": world["id"], "source": source_path.name, "osm_sha256": digest.hexdigest(),
                    "source_bounds": bounds, "counts": counts, "attribution": "© OpenStreetMap contributors, ODbL 1.0",
                    "terrain": "not acquired; do not publish a flat substitute",
                    "height": "source tags preserved; no extra heights verified"}
        for path, data in ((stage / "world.json", world), (stage / "tools" / "site.json", site),
                           (stage / "data" / "staging-provenance.json", evidence)):
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stage.rename(destination)
    return evidence

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("world")
    parser.add_argument("osm_gz")
    parser.add_argument("stage")
    args = parser.parse_args()
    print(json.dumps(prepare(args.world, args.osm_gz, args.stage), ensure_ascii=False, indent=2))
