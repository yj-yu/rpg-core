"""Compile evidence-separated urban road render profiles; retain original centerlines."""
import argparse, collections, json, math, re
from pathlib import Path
import xml.etree.ElementTree as ET

# Widths are illustrative defaults, not measured Korean road dimensions.
DRIVE={"motorway":(14,4),"trunk":(14,4),"primary":(13,4),"secondary":(9,2),
       "tertiary":(7,2),"residential":(5.8,2),"unclassified":(6,2),
       "service":(4,1),"living_street":(4.5,1)}
FOOT={"pedestrian":4,"footway":2,"path":1.6,"cycleway":2.5,"steps":2,"track":3}
PAVED={"asphalt":"asphalt","paved":"asphalt","concrete":"concrete","concrete:plates":"concrete",
       "paving_stones":"pavers","sett":"pavers","cobblestone":"pavers","gravel":"gravel",
       "fine_gravel":"gravel","compacted":"gravel","ground":"earth","dirt":"earth",
       "earth":"earth","unpaved":"earth","sand":"earth","grass":"earth"}

def metres(s,lo=.4,hi=60):
    if not isinstance(s,str):return None
    m=re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(m|ft)?\s*",s)
    if not m:return None
    v=float(m[1])*(.3048 if m[2]=="ft" else 1)
    return round(v,3) if math.isfinite(v) and lo<=v<=hi else None

def integer(s,lo=1,hi=12):
    return int(s) if isinstance(s,str) and re.fullmatch(r"\d{1,2}",s) and lo<=int(s)<=hi else None

def positive_tag(tags,key):
    return bool(tags.get(key) and tags[key] not in ("no","false","0"))

def profile(road):
    kind=road["t"];base=kind.removesuffix("_link")
    ev=road.get("road_evidence",{});tags=ev.get("tags",{}) if ev.get("status")=="exact-geometry" else {}
    structure="tunnel" if road.get("tu") or positive_tag(tags,"tunnel") else "bridge" if positive_tag(tags,"bridge") else "layered" if tags.get("layer") not in (None,"0","+0","-0") else "at-grade-assumed"
    mode="vehicle" if base in DRIVE else "path" if kind in FOOT else "water" if kind=="waterway" else "other"
    lanes=integer(tags.get("lanes")) if mode=="vehicle" else None
    forward=integer(tags.get("lanes:forward")) if mode=="vehicle" else None
    backward=integer(tags.get("lanes:backward")) if mode=="vehicle" else None
    shared=integer(tags.get("lanes:both_ways")) if mode=="vehicle" else None
    one=tags.get("oneway") in ("yes","1","true","-1") or (tags.get("oneway") is None and tags.get("junction")=="roundabout")
    directional=(forward+backward+(shared or 0)) if forward and backward and not one else (backward if tags.get("oneway")=="-1" else forward) if one else None
    conflict=bool(lanes and directional and lanes!=directional)
    count=lanes or (directional if directional and directional<=12 else None)
    default=DRIVE.get(base,(0,0))
    visual_lanes=count or (1 if kind.endswith("_link") else max(1,default[1]//2) if one else default[1])
    lane_basis="osm-lanes-tag" if lanes else "osm-directional-lanes" if count else "illustrative-road-class" if mode=="vehicle" else "none"
    known_width=metres(tags.get("width")) if mode in ("vehicle","path") else None
    if mode=="vehicle":
        width=known_width or (count*(3.25 if base in ("motorway","trunk","primary") else 3.0) if count else default[0]*visual_lanes/max(1,default[1]))
        basis="osm-width-tag" if known_width is not None else "estimated-from-tagged-lanes" if count else "illustrative-road-class"
    elif mode=="path":
        width=known_width or FOOT[kind];basis="osm-width-tag" if known_width is not None else "illustrative-path-class"
    else:
        width=3 if mode=="water" else 0;basis="legacy-water-width" if mode=="water" else "not-rendered"
    oneway=tags.get("oneway")
    direction="oneway" if oneway in ("yes","1","true","-1") or (oneway is None and tags.get("junction")=="roundabout") else "twoway" if oneway in ("no","0","false") else "unknown"
    # Unknown sides can get an explicitly illustrative arterial sidewalk, never a claim.
    sidewalks={}
    for side in ("left","right"):
        specific=tags.get("sidewalk:"+side, tags.get("sidewalk:both"))
        general=tags.get("sidewalk")
        if specific is not None:
            exists=specific=="yes";sb="osm-side-tag" if exists else "source-no-or-separate" if specific in ("no","separate") else "unresolved"
        elif general in ("both","left","right","no","none","separate"):
            exists=general in ("both",side);sb="osm-sidewalk-tag" if exists else "source-no-or-separate"
        elif general is not None:
            exists=False;sb="side-unspecified"
        else:
            exists=base in ("primary","secondary","tertiary") and kind==base;sb="illustrative-arterial" if exists else "unknown"
        sw=metres(tags.get("sidewalk:"+side+":width",tags.get("sidewalk:both:width")),.5,8) if exists else None
        sidewalks[side]={"width_m":sw or (2 if exists else 0),"basis":sb,"width_basis":"osm-width-tag" if sw else "illustrative-width" if exists else "none"}
    if mode!="vehicle" or structure!="at-grade-assumed":
        sidewalks={k:{"width_m":0,"basis":"not-rendered","width_basis":"none"} for k in sidewalks}
    surface=PAVED.get(tags.get("surface"))
    return {"mode":mode,"width_m":round(width,2),"width_basis":basis,
            "lanes":lanes,"visual_lanes":visual_lanes if mode=="vehicle" else 0,
            "lane_basis":lane_basis,"effective_lanes":count,"lane_conflict":conflict,
            "direction":direction,"forward_lanes":forward,"backward_lanes":backward,"shared_lanes":shared,
            "turn_lanes":{k:tags[k] for k in ("turn:lanes","turn:lanes:forward","turn:lanes:backward") if k in tags},
            "surface":surface or ("asphalt" if mode=="vehicle" else "earth" if kind in ("path","track") else "pavers" if mode=="path" else mode),
            "surface_basis":"osm-surface-tag" if surface else "illustrative-surface",
            "structure":structure,"sidewalks":sidewalks,
            "detail":mode in ("vehicle","path") and structure=="at-grade-assumed",
            "osm_way":ev.get("osm_way")}

def crossings(data,nodes,ways):
    lon,lat=data["origin"];kx=111320*math.cos(math.radians(lat));ky=110574
    def project(p):return [round((p[0]-lon)*kx,1),round(-(p[1]-lat)*ky,1)]
    index=collections.defaultdict(list)
    for r in data["r"]:
        p=r["road_profile"];wid=p["osm_way"]
        if not p["detail"] or p["mode"]!="vehicle" or not wid or wid not in ways:continue
        refs=ways[wid]
        for i,ref in enumerate(refs):
            if ref not in nodes or nodes[ref][1].get("highway")!="crossing":continue
            a=refs[max(0,i-1)];b=refs[min(len(refs)-1,i+1)]
            if a not in nodes or b not in nodes:continue
            x,z=project(nodes[a][0]);u,v=project(nodes[b][0]);d=math.hypot(u-x,v-z)
            if d>0:index[ref].append((wid,[(u-x)/d,(v-z)/d],p["width_m"]))
    out=[]
    for nid,(coord,t) in nodes.items():
        if t.get("highway")!="crossing":continue
        c=project(coord);x0,z0,x1,z1=data["bounds"]
        if not(x0<=c[0]<=x1 and z0<=c[1]<=z1):continue
        mark=t.get("crossing:markings");ct=t.get("crossing")
        zebra=mark in ("zebra","zebra:double","zebra:paired") or ct=="zebra"
        marked=zebra or mark=="yes" or ct=="marked"
        if mark=="no" or ct in ("unmarked","no"):marked=False;zebra=False
        hits=index.get(nid,[])
        row={"osm_node":nid,"c":c,"source_tags":{k:t[k] for k in ("highway","crossing","crossing:markings","crossing:signals") if k in t},
             "marking":"zebra" if zebra else "marked-unspecified" if marked else "unmarked-or-unknown",
             "render":False,"match":"unique-road" if len(hits)==1 else "ambiguous" if hits else "unmatched"}
        if len(hits)==1:
            wid,d,w=hits[0];row.update(road_way=wid,direction=d,width_m=w,render=marked)
        out.append(row)
    return out

def annotate(data,nodes=None,ways=None):
    counts=collections.Counter();width=collections.Counter();structure=collections.Counter();surfaces=collections.Counter()
    for r in data["r"]:
        p=profile(r);r["road_profile"]=p;counts[p["mode"]]+=1;structure[p["structure"]]+=1
        if p["mode"] in ("vehicle","path"):width[p["width_basis"]]+=1;surfaces[p["surface_basis"]]+=1
    cross=crossings(data,nodes or {},ways or {})
    data["roadCrossings"]=cross
    return {"status":"road-profile-illustrative-render","records":len(data["r"]),"modes":dict(counts),
            "width_basis":dict(width),"surface_basis":dict(surfaces),"structure":dict(structure),
            "tagged_lanes":sum(r["road_profile"]["effective_lanes"] is not None for r in data["r"]),
            "directional_conflicts":sum(r["road_profile"]["lane_conflict"] for r in data["r"]),
            "lane_basis":dict(collections.Counter(r["road_profile"]["lane_basis"] for r in data["r"] if r["road_profile"]["mode"]=="vehicle")),
            "renderable_roads":sum(r["road_profile"]["detail"] for r in data["r"]),
            "mapped_crossings":len(cross),"marked_unique_crossings":sum(c["render"] for c in cross),
            "limitations":["OSM source tags are not independently surveyed dimensions.","Untagged widths, lane layouts, sidewalk widths and surface colors are visual defaults.","No bridge deck height, tunnel geometry or grade separation is inferred.","Marked crossings with unspecified markings use an illustrative paint pattern only."]}

def run(stage):
    stage=Path(stage);nodes={};ways={}
    raw=stage/"data/raw"
    for file in sorted((raw/"osm").glob("t*.osm"))+sorted(raw.glob("campus*.osm")):
        root=ET.parse(file).getroot()
        for n in root.iter("node"):
            nodes[n.get("id")]=((float(n.get("lon")),float(n.get("lat"))),{t.get("k"):t.get("v") for t in n.findall("tag")})
        for w in root.iter("way"):
            ways[w.get("id")]=[n.get("ref") for n in w.findall("nd")]
    path=stage/"campus.json";data=json.loads(path.read_text())
    if not all("road_evidence" in r for r in data["r"]):raise ValueError("Run road_evidence first")
    report=annotate(data,nodes,ways)
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    (stage/"data/road-profile.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Road realism",json.dumps(report,ensure_ascii=False))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("stage");run(p.parse_args().stage)
