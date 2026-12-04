# RPG Core handoff / 인계

2026-12-04: DEM-only acquisition and offline fixture tests verified by WORLD stage run 47319067269. Added exact-ID city building classification and explicit unit-safe height provenance, with three new fixture tests; pending staging run verification. See docs/CITY-CLASSIFICATION.md. No existing runtime changed.

Verified by [WORLD staging run 47328604460](https://github.com/yj-yu/world-rpg-template/actions/runs/47328604460): five fixture tests passed; 665 exact OSM way joins out of 668 staged Yongam buildings; no legacy lecture classes after classification. No independent height measurements. All three relation footprints lacking IDs remain generic. Rendering and public deployment not tested. Apartment default (15 m) is illustrative, not a surveyed value.

2026-12-04: Added optional direction-preserving exact-geometry road evidence join and three fixture tests. No geometry changed. Real Yongam coverage and fixture results pending staging. See docs/ROAD-EVIDENCE.md.

2026-12-04: Added independent surrounding DEM ring builder and exact-ID floor evidence/visual profile importer with four fixture tests. Real-map and browser verification pending. No existing world deployment changed by this commit.

Added city_shops.py, public-facing category filters, exact footprint matching, provenance and four offline fixtures. Supports OSM and optional dated SEMAS CSV. No live imagery review or real-data test claimed until staging workflow succeeds.

Added road_profile.py and four offline fixtures: explicit OSM width/lane/sidewalk tags separated from class defaults, exact-node crossing matches, unresolved grade-separated roads. Real dataset and visual tests pending; no measured-width or surveyed-road claim.

Lane update: directional lane count and shared-lane tags, conflict recording, one-way defaults and complete lane review export. Official source acquisition remains open; no fabricated count. Tests pending WORLD staging.

2026-12-05: Added independent source-sector and grade-crossing survey planner. 11 fixture assertions passed in V8 (Node CLI not run); processed actual preserved Yongam GeoJSON blob e8288e96a0088c48d3d8421efffb83652572ff4a with counts {"crossing":1,"building":677,"waterway":12,"road":1156,"path":127}, 138 sectors, 48 grade-tagged source candidates and 59 directed interior crossing candidates. Source screening only, not current renderer or photo QA. No deployment changes.
