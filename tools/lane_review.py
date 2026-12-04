"""Export all vehicle ways as a review queue; no fabricated survey data.
Run after road_profile.py. Exact source geometry remains in campus.json.
"""
import argparse,csv,json
from pathlib import Path
def run(stage):
    stage=Path(stage);d=json.loads((stage/"campus.json").read_text())
    rows=[]
    for r in d["r"]:
        p=r["road_profile"]
        if p["mode"]!="vehicle":continue
        rows.append({"osm_way":p["osm_way"] or "", "road_name":r.get("n") or "", "class":r["t"], "lanes_source":p["effective_lanes"] or "", "lane_basis":p["lane_basis"],"visual_lanes":p["visual_lanes"],"direction":p["direction"],"width_m":p["width_m"],"width_basis":p["width_basis"],"structure":p["structure"],"source_url":"https://www.openstreetmap.org/way/"+p["osm_way"] if p["osm_way"] else "", "review":"needs-source-review" if p["effective_lanes"] is None or p["lane_conflict"] else "osm-tag-only", "reviewed_lanes":"","review_source":"","review_date":"","direction_notes":""})
    rows.sort(key=lambda r:(r["class"] not in ("primary","secondary","trunk","tertiary"),r["review"]!="needs-source-review",r["road_name"],r["osm_way"]))
    path=stage/"data/lane-review.csv"
    if rows:
        with path.open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print("Lane audit queue",len(rows),"vehicle ways")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("stage");run(p.parse_args().stage)
