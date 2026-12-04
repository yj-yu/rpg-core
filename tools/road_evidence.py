"""Attach exact, direction-preserving OSM way evidence to legacy road lines.

No layer, width, lane count or accessibility is invented. A missing tag is
unknown, not a negative assertion. Geometry that cannot be joined uniquely
is preserved with an unresolved status.
"""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

TAGS = ("highway", "waterway", "bridge", "tunnel", "layer", "level",
        "width", "lanes", "surface", "sidewalk", "sidewalk:left",
        "sidewalk:right", "oneway", "access", "foot", "bicycle",
        "motor_vehicle", "service", "covered", "ford", "embankment", "junction",
        "lanes:forward", "lanes:backward", "lanes:both_ways", "turn:lanes",
        "turn:lanes:forward", "turn:lanes:backward", "sidewalk:both",
        "sidewalk:left:width", "sidewalk:right:width", "sidewalk:both:width")
WATER = {"stream", "river", "canal", "ditch"}

def road_key(kind, name, points):
    return kind, name, tuple(tuple(p) for p in points)

def annotate(data, nodes, ways):
    lon, lat = data["origin"]
    kx = 111320 * math.cos(math.radians(lat))
    def project(point):
        return [round((point[0] - lon) * kx, 1),
                round(-(point[1] - lat) * 110574, 1)]
    candidates = defaultdict(list)
    for wid, (refs, tags) in ways.items():
        kind = tags.get("highway")
        if not kind and tags.get("waterway") in WATER:
            kind = "waterway"
        if not kind:
            continue
        points = [project(nodes[n]) for n in refs if n in nodes]
        if len(points) < 2:
            continue
        candidates[road_key(kind, tags.get("name"), points)].append(
            (wid, tags, len(points) == len(refs)))
    counts = Counter()
    structures = Counter()
    for road in data["r"]:
        hits = candidates.get(road_key(road["t"], road.get("n"), road["p"]), [])
        if len(hits) != 1:
            evidence = {"status": "ambiguous" if hits else "unmatched"}
        elif not hits[0][2]:
            evidence = {"status": "incomplete-source"}
        else:
            wid, tags, _ = hits[0]
            evidence = {"status": "exact-geometry", "osm_way": str(wid),
                        "tags": {k: tags[k] for k in TAGS if k in tags}}
            for k in ("bridge", "tunnel", "layer", "width", "lanes", "sidewalk", "surface"):
                if k in tags:
                    structures[k] += 1
        road["road_evidence"] = evidence
        counts[evidence["status"]] += 1
    return {"status": "road-evidence-only", "roads": len(data["r"]),
            "matches": dict(counts), "source_tag_counts": dict(structures),
            "limitations": ["Exact projected geometry is not a surveyed road width.",
                            "Absent tags are unknown. No bridge deck elevation is inferred.",
                            "No route, collision or access validation is implied."]}

def run(stage):
    stage = Path(stage)
    nodes, ways = {}, {}
    raw = stage / "data/raw"
    # Match the legacy converter's file precedence and projection.
    files = sorted((raw / "osm").glob("t*.osm")) + sorted(raw.glob("campus*.osm"))
    if not files:
        raise ValueError("No preserved OSM XML source")
    for file in files:
        root = ET.parse(file).getroot()
        for n in root.iter("node"):
            nodes[n.get("id")] = (float(n.get("lon")), float(n.get("lat")))
        for w in root.iter("way"):
            ways[w.get("id")] = ([n.get("ref") for n in w.findall("nd")],
                                 {t.get("k"): t.get("v") for t in w.findall("tag")})
    path = stage / "campus.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    result = annotate(data, nodes, ways)
    if not data["r"] or not result["matches"].get("exact-geometry"):
        raise ValueError("No exact road evidence; check the source/projection")
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n",
                    encoding="utf-8")
    (stage / "data/road-evidence.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage")
    run(parser.parse_args().stage)
