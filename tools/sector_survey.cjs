"use strict";
// Optional, read-only source review planner. Does not verify rendered geometry or imagery.
const {readFileSync,writeFileSync}=require("node:fs");
const finite=x=>typeof x==="number"&&Number.isFinite(x);
const truth=x=>x!=null&&!["no","false","0",""].includes(x);
const boxOf=pts=>pts.reduce((b,p)=>[Math.min(b[0],p[0]),Math.min(b[1],p[1]),Math.max(b[2],p[0]),Math.max(b[3],p[1])],[Infinity,Infinity,-Infinity,-Infinity]);
const overlaps=(a,b)=>a[0]<=b[2]&&a[2]>=b[0]&&a[1]<=b[3]&&a[3]>=b[1];
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1]];
const cross=(a,b)=>a[0]*b[1]-a[1]*b[0];
const lerp=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
const distance=(a,b)=>Math.hypot(...sub(a,b));
function clip(a,b,box){
 let lo=0,hi=1;const d=sub(b,a);
 for(let i=0;i<2;i++){
  if(d[i]===0){if(a[i]<box[i]||a[i]>box[i+2])return null;continue;}
  const t=(box[i]-a[i])/d[i],u=(box[i+2]-a[i])/d[i];
  lo=Math.max(lo,Math.min(t,u));hi=Math.min(hi,Math.max(t,u));if(lo>=hi)return null;
 }
 const p=lerp(a,b,lo),q=lerp(a,b,hi);return distance(p,q)>1e-6?[p,q]:null;
}
// Split a clipped segment by every grid boundary. Midpoints assign a
// half-open sector, so an edge lying on a grid line is counted only once.
function splitSectors(a,b,cell){
 const d=sub(b,a),len=distance(a,b);if(len<=1e-6)return [];
 const cuts=[0,1];
 for(let axis=0;axis<2;axis++){
  if(Math.abs(d[axis])<1e-10)continue;
  const lo=Math.min(a[axis],b[axis]),hi=Math.max(a[axis],b[axis]);
  for(let k=Math.floor(lo/cell)+1;k*cell<hi;k++){
   const t=(k*cell-a[axis])/d[axis];if(t>1e-10&&t<1-1e-10)cuts.push(t);
  }
 }
 cuts.sort((a,b)=>a-b);const out=[];
 for(let i=1;i<cuts.length;i++){
  const lo=cuts[i-1],hi=cuts[i];if(hi-lo<1e-10)continue;
  const p=lerp(a,b,(lo+hi)/2);
  out.push({sector:Math.floor(p[0]/cell)+":"+Math.floor(p[1]/cell),length_m:(hi-lo)*len});
 }
 return out;
}
function intersection(a,b,c,d){
 const r=sub(b,a),s=sub(d,c),det=cross(r,s);if(Math.abs(det)<1e-9)return null;
 const q=sub(c,a),t=cross(q,s)/det,u=cross(q,r)/det;
 return t>1e-7&&t<1-1e-7&&u>1e-7&&u<1-1e-7?lerp(a,b,t):null;
}
function survey(doc,world,revision,cell=250){
 if(doc?.type!=="FeatureCollection"||!Array.isArray(doc.features)||!revision||!finite(cell)||cell<50||cell>1000)throw Error("Invalid source/revision/sector");
 const [lon,lat]=world.origin||[],bb=world.bbox;
 if(bb?.length!==4||![lon,lat,...bb].every(finite)||Math.abs(lat)>85||bb[0]>=bb[2]||bb[1]>=bb[3]||lon<bb[0]||lon>bb[2]||lat<bb[1]||lat>bb[3])throw Error("Invalid bounds");
 const sx=111320*Math.cos(lat*Math.PI/180),sz=110574;
 const project=p=>{if(!Array.isArray(p)||p.length<2||!p.slice(0,2).every(finite))throw Error("Invalid coordinate");return [(p[0]-lon)*sx,(lat-p[1])*sz];};
 const inverse=p=>[+(lon+p[0]/sx).toFixed(7),+(lat-p[1]/sz).toFixed(7)];
 const extent=boxOf([project(bb.slice(0,2)),project(bb.slice(2,4))]);
 const sector=p=>Math.floor(p[0]/cell)+":"+Math.floor(p[1]/cell);
 const grade=t=>truth(t.tunnel)?"tunnel":truth(t.bridge)?"bridge":t.layer!=null&&!["0","+0","-0"].includes(t.layer)?"layered":"at-grade-or-unknown";
 const paths=new Set(["footway","path","pedestrian","cycleway","steps","track","bridleway"]);
 const seen=new Set(),rows=[],lines=[],sectors={},counts={},routeSectors={};
 for(const f of doc.features){
  const id=f.id,t=f.properties?.tags||{},g=f.geometry;
  if(typeof id!=="string"||! /^(way|relation|node)\/\d+$/.test(id)||seen.has(id))throw Error("Missing/duplicate source ID: "+id);seen.add(id);
  if(!g)continue;
  const kind=truth(t.building)||truth(t["building:part"])?"building":t.highway==="crossing"?"crossing":t.highway?(paths.has(t.highway)?"path":"road"):t.waterway?"waterway":null;
  if(!kind)continue;
  let focus,length=0;const segments=[];
  if(kind==="building"){
   const polys=g.type==="Polygon"?[g.coordinates]:g.type==="MultiPolygon"?g.coordinates:[];
   const pts=polys.flatMap(p=>p[0].map(project));if(!pts.length)continue;
   const b=boxOf(pts);if(!overlaps(b,extent))continue;
   focus=[(Math.max(b[0],extent[0])+Math.min(b[2],extent[2]))/2,(Math.max(b[1],extent[1])+Math.min(b[3],extent[3]))/2];
  }else if(kind==="crossing"){
   if(g.type!=="Point")continue;focus=project(g.coordinates);if(!overlaps([...focus,...focus],extent))continue;
  }else{
   const parts=g.type==="LineString"?[g.coordinates]:g.type==="MultiLineString"?g.coordinates:[];
   for(const part of parts){const pts=part.map(project);for(let i=1;i<pts.length;i++){const original=[pts[i-1],pts[i]],p=clip(...original,extent);if(p){segments.push({p,original,b:boxOf(p)});length+=distance(...p);}}}
   if(!segments.length)continue;
   let remain=length/2;for(const s of segments){const l=distance(...s.p);if(remain<=l){focus=lerp(...s.p,remain/l);break;}remain-=l;}focus=focus||segments.at(-1).p[1];
  }
  const row={id,kind,sector:sector(focus),focus_lonlat:inverse(focus),source_url:"https://www.openstreetmap.org/"+id,source_revision:f.properties?.revision||null,review_state:"unseen",name:t.name||null,access:t.access||null,structure:grade(t),height_tag:t.height||null,levels_tag:t["building:levels"]||null,width_tag:t.width||null,lanes_tag:t.lanes||null,sidewalk_tag:t.sidewalk||null,surface_tag:t.surface||null,views:kind==="building"?["east","west","south","north","top"]:kind==="crossing"?["approach","side"]:["start","end","cross_section"]};
  if(segments.length){
   row.length_in_scope_m=+length.toFixed(1);lines.push({row,segments,box:boxOf(segments.flatMap(s=>s.p))});
   // Keep the original primary sector counts for compatibility, but include
   // every positive-length road/path/water segment in the local audit queue.
   const coverage=new Map();
   for(const s of segments)for(const part of splitSectors(...s.p,cell))coverage.set(part.sector,(coverage.get(part.sector)||0)+part.length_m);
   row.route_sectors=[...coverage].sort((a,b)=>a[0].localeCompare(b[0])).map(([sector,length_m])=>({sector,length_m:+length_m.toFixed(3)}));
   for(const [key,metres] of coverage){
    const entry=routeSectors[key]??={road_m:0,path_m:0,waterway_m:0,ids:{road:[],path:[],waterway:[]}};
    entry[kind+"_m"]+=metres;entry.ids[kind].push(id);
   }
  }
  rows.push(row);counts[kind]=(counts[kind]||0)+1;
  const sec=sectors[row.sector]??={building:0,road:0,path:0,crossing:0,waterway:0,grade_candidates:0};sec[kind]++;
  if(segments.length&&row.structure!=="at-grade-or-unknown"&&kind!=="waterway")sec.grade_candidates++;
 }
 const candidates=[];
 for(const a of lines){
  if(a.row.kind==="waterway"||a.row.structure==="at-grade-or-unknown")continue;
  const crossings=[],keys=new Set();
  for(const b of lines){
   if(a===b||!overlaps(a.box,b.box))continue;
   for(const x of a.segments)for(const y of b.segments){
    if(!overlaps(x.b,y.b))continue;
    const p=intersection(...x.original,...y.original);
    if(!p||!overlaps([...p,...p],extent))continue;
    const pos=inverse(p),key=b.row.id+":"+pos.join(",");
    if(keys.has(key))continue;keys.add(key);crossings.push({other_id:b.row.id,other_kind:b.row.kind,other_structure:b.row.structure,focus_lonlat:pos});
   }
  }
  candidates.push({id:a.row.id,structure:a.row.structure,sector:a.row.sector,source_url:a.row.source_url,length_in_scope_m:a.row.length_in_scope_m,focus_lonlat:a.row.focus_lonlat,crossings:crossings.sort((x,y)=>x.other_id.localeCompare(y.other_id)||x.focus_lonlat[0]-y.focus_lonlat[0]||x.focus_lonlat[1]-y.focus_lonlat[1])});
 }
 rows.sort((a,b)=>a.sector.localeCompare(b.sector)||a.id.localeCompare(b.id));candidates.sort((a,b)=>b.crossings.length-a.crossings.length||a.id.localeCompare(b.id));
 for(const entry of Object.values(routeSectors))for(const kind of ["road","path","waterway"]){entry[kind+"_m"]=+entry[kind+"_m"].toFixed(3);entry.ids[kind].sort();}
 return {schema_version:2,source_revision:revision,source_license:doc.license||null,attribution:doc.attribution||null,world_id:world.id,bbox:bb,sector_m:cell,scope:"Source objects intersecting world bounds; buildings use bounding boxes; one primary sector per object, plus all positive-length route sectors.",counts,sector_counts:sectors,route_sector_coverage:routeSectors,grade_candidates:candidates,rows,limitations:["Source screening only, not counts of loaded engine instances or independent visual observations.","All rows remain unseen. Source tags are not independent surveys or proof of public access.","Strict interior line intersections are observation candidates only; shared endpoints, overlaps and near misses are excluded. No deck elevation or connectivity is inferred.","Coordinates are inspection anchors, not surveyed camera positions or directions."]};
}
module.exports={survey,clip,intersection,splitSectors};
if(require.main===module){
 const [source,world,revision,out]=process.argv.slice(2);
 if(!out)throw Error("Usage: node tools/sector_survey.cjs SOURCE.geojson WORLD.json SOURCE_REVISION NEW_OUTPUT.json");
 const r=survey(JSON.parse(readFileSync(source,"utf8")),JSON.parse(readFileSync(world,"utf8")),revision);
 writeFileSync(out,JSON.stringify(r,null,2)+"\n",{flag:"wx"});
 console.log(JSON.stringify({counts:r.counts,sectors:Object.keys(r.sector_counts).length,grade_candidates:r.grade_candidates.length}));
}
