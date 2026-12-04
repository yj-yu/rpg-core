---
name: real-world-reconstruction
description: Reconstruct public real-world geography, terrain, building heights and facades with traceable evidence and efficient 3D assets.
---
# Evidence-first reconstruction
- Preserve OSM identifiers, footprints, road geometry and attribution. Use permitted DEM data and record resolution/date; never silently flatten missing terrain.
- Match individual buildings to official building records, open GIS or OSM height tags. Prefer documented height in meters, then verified above-ground floors with explicitly estimated floor-to-floor conversion, then labeled visual estimate. Never apply a complex-wide maximum to every tower. Unknown is unknown.
- Keep evidence per feature: source URL, access date, feature ID, license, measured/derived/estimated status, value and uncertainty. Resolve conflicts explicitly. Keep original tags.
- Use only imagery whose terms allow the intended analysis, model derivation or texture redistribution. Mapillary or openly licensed photographs may be used subject to their terms; do not copy or trace restricted Google/Naver/Kakao imagery or 3D assets. Do not store faces, plates or private details. Never commit access tokens.
- Model landmark silhouettes, roof forms, facade rhythm, entrances and public surroundings in Blender or procedural geometry; export glTF/GLB with correct scale and orientation. Reuse generic materials, bake AO, use texture atlases, LOD and instancing. Maintain silhouette in low quality.
- Compare rendered and lawful reference viewpoints, check terrain contact, collision, road width, occlusion, z-fighting and night lighting. Desktop 60 fps and mobile 30 fps are targets, not claims without measurements.
- Publish coverage: building count, explicit height count, derived floor count, estimated count, terrain coverage and verified facade count. Record screenshots and test results; no fabricated evidence. Keep ODbL and third-party asset notices separate from code license.

## City commerce extension
Read the full pinned [original reconstruction skill and scripts](https://github.com/yj-yu/world-rpg-template/tree/main/skills/real-world-reconstruction) and its [urban-commerce extension](https://github.com/yj-yu/world-rpg-template/blob/main/skills/real-world-reconstruction/references/urban-commerce.md). Do not substitute this short local guide for the original full-map review. Use `tools/city_shops.py` for lawful OSM/SEMAS commerce import; see docs/CITY-SHOPS.md. Validate unique footprint associations, separate dated records from verified facade/door observations, and create original illustrative storefronts without proprietary imagery. Keep each world independently runnable.
