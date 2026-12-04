"""Import public-facing OSM and optional dated SEMAS shops; associate only unique footprints.
No proprietary map scraping, raw personal details, inferred doors or current-hours claims.
"""
import argparse, collections, csv, hashlib, json, math, re, unicodedata
from pathlib import Path
import xml.etree.ElementTree as ET

SOURCE="https://www.data.go.kr/data/15083033/fileData.do"
OSM_CATS={"convenience":"convenience","supermarket":"market","bakery":"bakery","greengrocer":"market","butcher":"market","hairdresser":"service","barber":"service","laundry":"service","clothes":"retail","books":"retail","stationery":"retail","florist":"retail","hardware":"retail","restaurant":"restaurant","fast_food":"restaurant","cafe":"cafe","ice_cream":"cafe"}
LABELS={"convenience":["편의점","Convenience store"],"market":["마트","Market"],"bakery":["빵집","Bakery"],"service":["생활 서비스","Local service"],"retail":["소매점","Retail shop"],"restaurant":["음식점","Restaurant"],"cafe":["카페","Cafe"]}
# A deliberately narrow set of public-facing categories; no medical/financial or home-office data.
SEMAS_CATS=[("convenience",r"편의점"),("market",r"슈퍼마켓|식료품 소매|과일.*채소|정육점"),("bakery",r"빵/도넛|제과점|베이커리"),("cafe",r"카페|커피|아이스크림"),("service",r"미용실|이용원|세탁소"),("restaurant",r"백반|한정식|국/탕|찌개|분식|김밥|만두|치킨|피자|중국집|일식|초밥|돈가스|구이/찜|횟집|냉면|국수|패스트푸드|햄버거"),("retail",r"문구|서점|꽃집|화초|의류 소매|철물")]
def project(p,origin):
    return [(p[0]-origin[0])*111320*math.cos(math.radians(origin[1])),-(p[1]-origin[1])*110574]
def within(p,bbox):
    return all(math.isfinite(x) for x in p) and bbox[0]<=p[0]<=bbox[2] and bbox[1]<=p[1]<=bbox[3]
def inside(p,poly):
    x,z=p;v=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]:v=not v
    return v
def text(s,n=100):
    return "".join(c for c in str(s or "").strip() if unicodedata.category(c)[0]!="C")[:n]
def normalized(s):
    return re.sub(r"[^\w가-힣]","",unicodedata.normalize("NFKC",s).casefold())
def floor_status(s):
    s=text(s,30)
    if not s:return "unknown"
    if re.fullmatch(r"(?:지상\s*)?0*1(?:\s*층)?",s):return "ground-reported"
    if re.search(r"지하|^B\d|^[-−]\d",s,re.I):return "non-ground"
    if re.fullmatch(r"(?:지상\s*)?\d+(?:\s*층)?",s):return "non-ground"
    return "unknown"
def osm_shops(stage,bbox):
    nodes={};ways={}
    for p in sorted((stage/"data/raw/osm").glob("*.osm")):
        root=ET.parse(p).getroot()
        for n in root.findall("node"):
            nodes[n.get("id")]=([float(n.get("lon")),float(n.get("lat"))],{t.get("k"):t.get("v") for t in n.findall("tag")})
        for w in root.findall("way"):
            ways[w.get("id")]=([n.get("ref") for n in w.findall("nd")],{t.get("k"):t.get("v") for t in w.findall("tag")})
    for kind,items in [("node",nodes),("way",ways)]:
        for ident,(geom,tags) in items.items():
            cat=OSM_CATS.get(tags.get("shop")) or OSM_CATS.get(tags.get("amenity"))
            if not cat or tags.get("access") in ("private","no") or tags.get("disused")=="yes" or tags.get("abandoned")=="yes":continue
            if kind=="node":p=geom
            else:
                if len(geom)<4 or geom[0]!=geom[-1] or any(n not in nodes for n in geom):continue
                pts=[nodes[n][0] for n in geom[:-1]];p=[sum(v[k] for v in pts)/len(pts) for k in (0,1)]
            if not within(p,bbox):continue
            name=text(tags.get("name"))
            level=text(tags.get("level"))
            floor="ground-reported" if level=="0" else "non-ground" if re.fullmatch(r"-?\d+(?:\.\d+)?",level) else "unknown"
            yield {"id":"osm-"+kind+"-"+ident,"source":"osm","source_ref":"https://www.openstreetmap.org/"+kind+"/"+ident,"name":name or LABELS[cat][0],"name_en":text(tags.get("name:en")) or (name if name else LABELS[cat][1]),"category":cat,"coordinates":p,"floor":floor,"named":bool(name),"building_way":ident if kind=="way" and tags.get("building") else None,"position_basis":"OSM point" if kind=="node" else "OSM area centroid"}
def csv_shops(path,bbox,snapshot):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        rd=csv.DictReader(f)
        required={"상가업소번호","상호명","상권업종소분류명","경도","위도"}
        if not required.issubset(rd.fieldnames or []):raise ValueError("Unrecognized SEMAS CSV headers")
        for row in rd:
            raw=text(row["상권업종소분류명"])
            cat=next((c for c,pat in SEMAS_CATS if re.search(pat,raw)),None)
            if not cat:continue
            try:p=[float(row["경도"]),float(row["위도"])]
            except (TypeError,ValueError):continue
            if not within(p,bbox):continue
            name=text(row["상호명"]);ident=text(row["상가업소번호"],80)
            if not name or not ident:continue
            # The source already masks personal-name trade names; never include any other personal fields.
            # Display category only for suspiciously short unqualified person-like names.
            if re.fullmatch(r"[가-힣]{2,3}",name):name=""
            # Branch is a public business label, not an address or contact.
            branch=text(row.get("지점명"),40) if name else ""
            if branch and branch not in name:name+=" "+branch
            yield {"id":"semas-"+ident,"source":"semas","source_ref":SOURCE,"snapshot":snapshot,"name":name or LABELS[cat][0],"name_en":name or LABELS[cat][1],"category":cat,"coordinates":p,"floor":floor_status(row.get("층정보")),"named":bool(name),"position_basis":"SEMAS published business coordinate"}
def associate(rows,data):
    polygons=[(i,b["p"],b) for i,b in enumerate(data["b"]) if len(b["p"])>=3]
    # Grid only indexes bbox candidates; exact polygon containment still required.
    grid=collections.defaultdict(list);byway=collections.defaultdict(list);cell=40
    for i,p,b in polygons:
        if b.get("osm") is not None:byway[str(b["osm"])].append(i)
        for x in range(math.floor(min(q[0] for q in p)/cell),math.floor(max(q[0] for q in p)/cell)+1):
            for z in range(math.floor(min(q[1] for q in p)/cell),math.floor(max(q[1] for q in p)/cell)+1):grid[x,z].append((i,p,b))
    out=[];seen=set();names=collections.defaultdict(list)
    for raw in rows:
        r=dict(raw)
        if r["id"] in seen:continue
        seen.add(r["id"]);p=project(r["coordinates"],data["origin"]);r["local"]=[round(x,2) for x in p]
        norm=normalized(r["name"]) if r["named"] else ""
        if norm and any(q["source"]!=r["source"] and math.dist(q["local"],p)<15 for q in names[norm]):continue
        exact=byway.get(str(r.get("building_way")),[]) if r.get("building_way") else []
        candidates=exact or [i for i,poly,b in grid[math.floor(p[0]/cell),math.floor(p[1]/cell)] if inside(p,poly)]
        r["match"]="unique-footprint" if len(candidates)==1 else "ambiguous" if candidates else "unmatched"
        r["building_index"]=candidates[0] if len(candidates)==1 else None
        if len(candidates)==1:r["building_osm_way"]=data["b"][candidates[0]].get("osm")
        # Physical storefront detail is illustrative; upper or unknown floor may not establish street level.
        r["frontage_candidate"]=bool(len(candidates)==1 and data["b"][candidates[0]]["k"] in ("commercial","other") and r["floor"]!="non-ground")
        out.append(r)
        if norm:names[norm].append(r)
    return out
def build(stage,csv_path=None,snapshot=None):
    stage=Path(stage);data=json.loads((stage/"campus.json").read_text());world=json.loads((stage/"world.json").read_text())
    rows=list(osm_shops(stage,world["bbox"]))
    source=[{"provider":"OSM","license":"ODbL 1.0","source":"preserved local OSM acquisition"}]
    if csv_path:
        if not snapshot or not re.fullmatch(r"\d{4}-\d{2}",snapshot):raise ValueError("SEMAS snapshot date required")
        digest=hashlib.sha256()
        with open(csv_path,"rb") as f:
            for chunk in iter(lambda:f.read(1024*1024),b""):digest.update(chunk)
        source.append({"provider":"SEMAS","source":SOURCE,"snapshot":snapshot,"sha256":digest.hexdigest(),"license":"public data listing: no use restrictions","limitations":"dated published records; not current verified opening status"})
        rows.extend(csv_shops(csv_path,world["bbox"],snapshot))
    shops=associate(rows,data);counts=collections.Counter(r["source"] for r in shops)
    result={"schema":1,"shops":shops,"sources":source,"report":{"total":len(shops),"source_counts":dict(counts),"matches":dict(collections.Counter(r["match"] for r in shops)),"frontage_candidates":sum(r["frontage_candidate"] for r in shops),"observed_facades":0,"deduplicated":len(rows)-len(shops),"limitations":["No store entrance, surveyed facade or current opening status inferred.","Unmatched or ambiguous records are search/map only.","Street-level candidate modules are illustrative, not verified storefronts."]}}
    (stage/"data/shops.json").write_text(json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    print("City shops",json.dumps(result["report"],ensure_ascii=False))
    return result
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("stage");p.add_argument("--semas-csv");p.add_argument("--snapshot");a=p.parse_args();build(a.stage,a.semas_csv,a.snapshot)
