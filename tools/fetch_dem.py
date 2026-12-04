"""Acquire only required Mapzen Terrarium DEM tiles for a staged city.

No OSM refresh or invented elevations. Python 3.9+, Pillow. Output provenance
records exact URLs and hashes; failed acquisitions never produce a complete report.
"""
import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
import tempfile
import urllib.request
from PIL import Image

ZOOM = 15
BASE = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium"

def tile(lon, lat):
    n = 2 ** ZOOM
    return (int((lon + 180) / 360 * n),
            int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n))

def required_tiles(bbox):
    w, s, e, n = bbox
    if not (-180 <= w < e < 180 and -85 <= s < n <= 85):
        raise ValueError("Invalid DEM bounds")
    x0, y0 = tile(w, n)
    x1, y1 = tile(e, s)
    if (x1 - x0 + 1) * (y1 - y0 + 1) > 64:
        raise ValueError("DEM acquisition exceeds 64 tiles; choose a smaller world")
    return [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]

def validate_png(data):
    with Image.open(io.BytesIO(data)) as im:
        if im.format != "PNG" or im.size != (256, 256) or im.mode not in ("RGB", "RGBA"):
            raise ValueError("Expected 256x256 RGB(A) Terrarium PNG")
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        im.load()

def download(url):
    req = urllib.request.Request(url, headers={"User-Agent": "WorldRPG-builder/1.0"})
    with urllib.request.urlopen(req, timeout=45) as response:
        data = response.read(2_000_001)
        if len(data) > 2_000_000:
            raise ValueError("DEM tile too large")
        return data

def acquire(stage, fetch=download):
    stage = Path(stage)
    site = json.loads((stage / "tools/site.json").read_text(encoding="utf-8"))
    coords = required_tiles(site["bbox"])
    folder = stage / "data/raw/dem"
    folder.mkdir(parents=True, exist_ok=True)
    report = stage / "data/dem-provenance.json"
    # Revalidate all bytes before asserting coverage. A failed retry cannot
    # leave an older complete report for different bounds.
    report.unlink(missing_ok=True)
    entries = []
    for x, y in coords:
        url = f"{BASE}/{ZOOM}/{x}/{y}.png"
        path = folder / f"{ZOOM}-{x}-{y}.png"
        if path.exists():
            data = path.read_bytes()
            validate_png(data)
        else:
            data = fetch(url)
            validate_png(data)
            with tempfile.NamedTemporaryFile(dir=folder, delete=False) as f:
                f.write(data)
                tmp = f.name
            os.replace(tmp, path)
        entries.append({"file": path.name, "url": url, "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest()})
    result = {"source": "Mapzen Terrain Tiles on AWS (SRTM/NASA and others)",
              "encoding": "Terrarium RGB", "zoom": ZOOM, "bbox": site["bbox"],
              "tiles": entries, "status": "complete",
              "limitation": "Source terrain is a sampled DEM, not surveyed street or building height."}
    report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage")
    args = parser.parse_args()
    print(json.dumps(acquire(args.stage), indent=2))
