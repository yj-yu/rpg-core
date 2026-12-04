"""Apply reviewed exact OSM-way floor evidence; never infer exact heights from a complex maximum."""
import argparse,collections,json,math
from pathlib import Path

def area(poly):
    return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1])))/2
def apply(data,profile):
    rows=profile.get("buildings",[])
    if len({str(r["osm_way"]) for r in rows})!=len(rows):raise ValueError("Duplicate evidence way")
    evidence={str(r["osm_way"]):r for r in rows}
    found=set();counts=collections.Counter()
    for b in data["b"]:
        key=str(b.get("osm"))
        ev=b["city_evidence"]
        if key in evidence:
            row=evidence[key];found.add(key)
            if b["k"]!=row["kind"]:raise ValueError("Evidence/building type conflict: "+key)
            floors=row["floors"]
            if type(floors) is not int or not 1<=floors<=150 or not row.get("sources") or not row.get("match_source"):raise ValueError("Incomplete floor evidence: "+key)
            if b["hs"]=="height":
                counts["existing_osm_height_retained"]+=1;continue
            if b["hs"]=="levels" and b["fl"]!=floors:raise ValueError("Conflicting floor evidence: "+key)
            spacing=row.get("floor_to_floor_m",3)
            if not math.isfinite(spacing) or not 2<=spacing<=5:raise ValueError("Invalid illustrative storey spacing")
            b.update(fl=floors,h=round(floors*spacing,2),hs="levels")
            ev.update(height_basis="estimated-from-reviewed-register-summary-levels",floor_evidence=row,measured_height=False)
            counts["reviewed_floor_records"]+=1
        elif b["hs"]=="default" and b["k"]=="apartments":
            rule=profile.get("apartment_visual_default")
            if rule and area(b["p"])>=rule["min_footprint_m2"]:
                # A local, visibly labeled approximation, not a building-level fact.
                fl=rule["floors"];m=rule["floor_to_floor_m"]
                if type(fl) is not int or not 1<=fl<=50 or not 2<=m<=5:raise ValueError("Invalid visual default")
                b.update(fl=fl,h=round(fl*m,2))
                ev.update(height_basis="illustrative-default",visual_profile="large apartment footprint; local illustrative massing",visual_profile_source=rule["basis"],measured_height=False)
                counts["illustrative_apartment_profile"]+=1
    missing=set(evidence)-found
    if missing:raise ValueError("Missing reviewed footprint IDs: "+", ".join(sorted(missing)))
    return {"status":"reviewed-floors-and-illustrative-massing","counts":dict(counts),"height_sources":dict(collections.Counter(b["hs"] for b in data["b"])),"measured_heights":sum(b["hs"]=="height" for b in data["b"]),"limitations":["Register summaries establish reported floor counts, not height in meters.","Visual profile is not evidence of any individual building's floor count."]}
def build(stage,profile):
    stage=Path(stage);p=stage/"campus.json";data=json.loads(p.read_text());profile=json.loads(Path(profile).read_text())
    report=apply(data,profile);p.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n")
    (stage/"data/height-evidence.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("stage");p.add_argument("profile");a=p.parse_args();build(a.stage,a.profile)
