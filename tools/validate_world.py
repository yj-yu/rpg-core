"""Validate the proposed ETAVERSE world manifest, without network access."""
import json, math, re, sys

def validate(d):
    if not isinstance(d, dict):
        raise ValueError("manifest must be an object")
    if type(d.get("schemaVersion")) is not int or d["schemaVersion"] != 1:
        raise ValueError("unsupported schemaVersion")
    if not re.fullmatch(r"[a-z0-9-]{2,24}", d.get("id", "")):
        raise ValueError("invalid world id")
    if d.get("type") not in ("campus", "neighborhood", "city"):
        raise ValueError("invalid world type")
    name = d.get("name")
    if not isinstance(name, dict) or not all(isinstance(name.get(k), str) and name[k].strip() for k in ("ko", "en")):
        raise ValueError("bilingual name required")
    def coords(key, n):
        v = d.get(key)
        if not isinstance(v, list) or len(v) != n or not all(type(x) in (int,float) and math.isfinite(x) for x in v):
            raise ValueError("invalid " + key)
        return v
    x,y = coords("origin", 2)
    w,s,e,n = coords("bbox", 4)
    if not (-180 <= w < e <= 180 and -85 <= s < n <= 85 and w <= x <= e and s <= y <= n):
        raise ValueError("invalid bounds or origin")
    f = d.get("features")
    keys = {"travel","multiplayer","vehicles","campusActivities","combat"}
    if not isinstance(f, dict) or set(f) != keys or not all(type(v) is bool for v in f.values()):
        raise ValueError("explicit boolean features required")
    if d["type"] != "campus" and (f["campusActivities"] or f["combat"]):
        raise ValueError("city baseline must disable campus activities and combat")
    if not isinstance(d.get("evidence"), str) or not re.fullmatch(r"docs/[A-Za-z0-9_-]+\.md", d["evidence"]):
        raise ValueError("local evidence document required")
    return d

if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            d = validate(json.load(f))
        print("Valid manifest:", d["id"])
    except (OSError, ValueError, TypeError, IndexError) as e:
        sys.exit(str(e))
