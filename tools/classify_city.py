"""Annotate staged city buildings from exact OSM way IDs, without guessing associations."""
import argparse
import collections
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

# Visual defaults, NOT surveyed heights. Never infer exact apartment floors.
DEFAULTS = {"apartments": (5, 3.0), "house": (2, 3.0), "commercial": (2, 3.6),
            "industrial": (1, 5.0), "education": (3, 3.5), "library": (2, 3.8),
            "civic": (2, 3.5), "religious": (1, 5.0), "hospital": (3, 3.8),
            "garage": (1, 2.7), "other": (2, 3.2)}
def classify(tags):
    b = tags.get("building", "")
    a = tags.get("amenity", "")
    if b in {"apartments", "residential", "dormitory"}:
        return "apartments" if b == "apartments" else "residential"
    if b in {"house", "detached", "semidetached_house", "terrace", "bungalow"}:
        return "house"
    if b in {"garage", "garages", "shed", "roof", "carport", "toilets", "kiosk", "container"}:
        return "garage"
    if b in {"school", "kindergarten", "college", "university"} or a in {"school", "kindergarten", "college", "university"}:
        return "education"
    if a == "library" or b == "library":
        return "library"
    if b in {"hospital", "clinic"} or a in {"hospital", "clinic"}:
        return "hospital"
    if b in {"church", "chapel", "cathedral", "temple", "mosque", "synagogue"} or a == "place_of_worship":
        return "religious"
    if b in {"industrial", "warehouse", "factory"}:
        return "industrial"
    if b in {"commercial", "retail", "office", "supermarket", "hotel"} or tags.get("shop") or tags.get("office") or a in {"restaurant", "cafe", "fast_food", "bank", "pharmacy"}:
        return "commercial"
    if b in {"civic", "public", "government", "fire_station", "train_station"} or a in {"townhall", "community_centre", "police", "fire_station", "post_office"}:
        return "civic"
    return "other"

def number(value, units=False):
    if not isinstance(value, str):
        return None
    match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(m|ft)?\s*" if units else r"\s*(\d+(?:\.\d+)?)\s*", value)
    if not match:
        return None
    v = float(match[1])
    if units and match[2] == "ft":
        v *= 0.3048
    return v if math.isfinite(v) and 0 < v <= (1000 if units else 150) else None

def annotate(building, tags):
    kind = classify(tags)
    height = number(tags.get("height"), units=True)
    levels = number(tags.get("building:levels"))
    default_levels, floor_height = DEFAULTS.get(kind, DEFAULTS["other"])
    if height is not None:
        h, hs = height, "height"
        fl = levels if levels is not None else max(1, round(h / floor_height))
    elif levels is not None:
        h, hs, fl = levels * floor_height, "levels", levels
    else:
        h, hs, fl = default_levels * floor_height, "default", default_levels
    return {**building, "k": kind, "h": round(h, 2), "hs": hs,
            "fl": max(1, int(math.ceil(fl))), "city_evidence": {
                "building_tag": tags.get("building"), "amenity_tag": tags.get("amenity"),
                "height_tag": tags.get("height"), "levels_tag": tags.get("building:levels"),
                "source": "osm-way" if building.get("osm") is not None else "unmatched",
                "height_basis": {"height":"OSM-tag-not-survey-verified", "levels":"estimated-from-OSM-levels",
                                 "default":"illustrative-default"}[hs]}}

def apply(stage):
    stage = Path(stage)
    path = stage / "campus.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    wanted = {str(b["osm"]) for b in data["b"] if b.get("osm") is not None}
    ways = {}
    for source in sorted((stage/"data/raw/osm").glob("*.osm")):
        for _, element in ET.iterparse(source, events=("end",)):
            if element.tag == "way":
                if element.get("id") in wanted:
                    tags = {t.get("k"):t.get("v") for t in element.findall("tag")}
                    key = element.get("id")
                    if key in ways and ways[key] != tags:
                        raise ValueError("Conflicting source tags for OSM way " + key)
                    ways[key] = tags
                element.clear()
            elif element.tag in ("node", "relation"):
                element.clear()
    result = []
    for b in data["b"]:
        key = str(b.get("osm"))
        if b.get("osm") is not None and key not in ways:
            raise ValueError("Missing exact OSM way " + key)
        result.append(annotate(b, ways.get(key, {})))
    if not result:
        raise ValueError("Empty building list")
    data["b"] = result
    report = {"status":"classified-staging-only", "buildings":len(result),
              "matched_ways":sum(b.get("osm") is not None for b in result),
              "unmatched":sum(b.get("osm") is None for b in result),
              "kinds":dict(collections.Counter(b["k"] for b in result)),
              "height_sources":dict(collections.Counter(b["hs"] for b in result)),
              "limitations":["OSM tags are not independent measurements.",
                             "Unmatched relation footprints remain generic; no name or proximity matching.",
                             "All default heights are illustrative, not actual floor counts.",
                             "No geometry, provenance files, terrain or real-world place records changed."]}
    path.write_text(json.dumps(data, ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    (stage/"data/city-classification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage")
    print(json.dumps(apply(parser.parse_args().stage),indent=2))
