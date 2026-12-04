# 주변 실제 지형 / Real surrounding terrain

The existing DEM is extended with Mapzen Terrarium tiles at zoom 15 using the same coordinate system as the city. The inner grid is copied exactly; the outer ring uses progressively spaced samples and a one-cell transition. Render only the outer quads, never a second overlapping copy of the city ground. Tile hashes, bounds and coverage are recorded. This is sampled elevation, not a surveyed model.

`python tools/surrounding_dem.py STAGE` after building campus.json and acquiring the inner DEM. Requires Pillow. Run `python -m unittest discover -s tests`. Retain the original OSM and DEM evidence. If the expanded region exceeds the DEM acquisition cap or a tile is missing, stop the build rather than invent mountains.

기존 도심 DEM의 경계 표본을 정확히 유지하고, 외곽만 실제 고도 자료로 확장한다. 외곽 지형을 지도 안에 겹쳐 그리지 않는다. 대기 원근과 실제 지형은 별개이며, 주변 산을 무작위로 생성하지 않는다.

`apply_height_evidence.py STAGE PROFILE.json` applies reviewed exact OSM-way floor records separately from illustrative visual profiles. It fails on missing IDs or conflicting evidence. A reported floor count multiplied by a storey-height assumption is still an estimated metric height. A complex maximum never becomes a verified value for every tower.
