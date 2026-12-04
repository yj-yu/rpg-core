"""Build a seam-aligned outer DEM grid for the copied RPG terrain, with provenance.
The interior samples are the already validated game grid; only the outer ring
is rendered. No procedural mountains, fictitious elevation or copied imagery.
"""
import argparse, json, math, shutil, tempfile
from pathlib import Path
from PIL import Image
from fetch_dem import acquire, tile, ZOOM

def axis(lo,hi,n,margin=0.4,outer=32):
    if not hi>lo or n<2 or outer<1: raise ValueError("Invalid terrain axis")
    width=hi-lo
    return [lo-width*margin*(i/outer)**1.3 for i in range(outer,0,-1)]+[lo+width*i/(n-1) for i in range(n)]+[hi+width*margin*(i/outer)**1.3 for i in range(1,outer+1)]

def sample(tiles,lon,lat):
    n=2**ZOOM
    fx=(lon+180)/360*n*256; fy=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n*256
    # Terrarium pixels represent samples; interpolate between adjacent tiles.
    ix,iy=math.floor(fx),math.floor(fy)
    u,v=fx-ix,fy-iy
    def get(x,y):
        tx,px=divmod(x,256);ty,py=divmod(y,256)
        rgb=tiles[(tx,ty)].getpixel((px,py))
        return rgb[0]*256+rgb[1]+rgb[2]/256-32768
    return (1-v)*((1-u)*get(ix,iy)+u*get(ix+1,iy))+v*((1-u)*get(ix,iy+1)+u*get(ix+1,iy+1))

def extend_grid(data, sampler, margin=0.4, outer=32):
    n=data["hm"]["n"]; hv=data["hm"]["v"]
    x0,z0,x1,z1=data["bounds"]; lon,lat=data["origin"]
    kx=111320*math.cos(math.radians(lat));ky=110574
    xs=axis(x0,x1,n,margin,outer);zs=axis(z0,z1,n,margin,outer)
    # Keep exactly the same boundary values as the primary terrain; transition
    # outside for one grid cell. Inner values are never resampled.
    values=[]
    for j,z in enumerate(zs):
        for i,x in enumerate(xs):
            ci=max(0,min(n-1,i-outer));cj=max(0,min(n-1,j-outer))
            if outer<=i<outer+n and outer<=j<outer+n:
                h=hv[cj*n+ci]
            else:
                h=sampler(lon+x/kx,lat-z/ky)
                dist=max(outer-i,i-(outer+n-1),outer-j,j-(outer+n-1))
                if dist==1:h=(h+hv[cj*n+ci])/2
            if not math.isfinite(h) or not -500<=h<=9000:raise ValueError("Invalid DEM sample")
            values.append(round(h,3))
    return {"schema":1,"source":"Mapzen Terrarium","x":xs,"z":zs,"v":values,"inner":{"start":outer,"size":n},"margin":margin}

def build(stage):
    stage=Path(stage);data=json.loads((stage/"campus.json").read_text())
    x0,z0,x1,z1=data["bounds"];lon,lat=data["origin"];kx=111320*math.cos(math.radians(lat));ky=110574
    xs=axis(x0,x1,data["hm"]["n"]);zs=axis(z0,z1,data["hm"]["n"])
    # Small padding covers bilinear samples crossing a tile boundary.
    bbox=[lon+xs[0]/kx-.0001,lat-zs[-1]/ky-.0001,lon+xs[-1]/kx+.0001,lat-zs[0]/ky+.0001]
    with tempfile.TemporaryDirectory(prefix="outer-dem-",dir=stage.parent) as tmp:
        root=Path(tmp);(root/"tools").mkdir();(root/"data/raw").mkdir(parents=True)
        (root/"tools/site.json").write_text(json.dumps({"bbox":bbox}))
        shutil.copytree(stage/"data/raw/dem",root/"data/raw/dem")
        report=acquire(root)
        tiles={}
        for p in (root/"data/raw/dem").glob("*.png"):
            z,x,y=map(int,p.stem.split("-"));tiles[x,y]=Image.open(p).convert("RGB")
        grid=extend_grid(data,lambda lon,lat:sample(tiles,lon,lat))
        (stage/"data/surrounding-terrain.json").write_text(json.dumps(grid,separators=(",",":"))+"\n")
        report["inner_grid_preserved"]=True
        report["outer_grid_shape"]=[len(grid["x"]),len(grid["z"])]
        report["limitation"]="Sampled surroundings, not survey-grade mountain or facade data. Only the outer ring is rendered."
        (stage/"data/surrounding-dem-provenance.json").write_text(json.dumps(report,indent=2)+"\n")
        # Keep exact tile bytes in the build artifact for reproduction.
        shutil.copytree(root/"data/raw/dem",stage/"data/raw/dem",dirs_exist_ok=True)
        print("Surrounding DEM:",len(report["tiles"]),"tiles;",len(grid["x"]),len(grid["z"]),"grid; preserved inner elevations")
        return grid
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("stage");build(p.parse_args().stage)
