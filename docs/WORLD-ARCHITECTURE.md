# ETAVERSE architecture decision: copy-first UNIV + WORLD

Status: approved direction. Preserve existing repositories, code layouts, independent deployments and Pages URLs. This supersedes the earlier mandatory core extraction proposal.

## Ownership
- univ-rpg: existing university hub and shared travel registry.
- univ-rpg-template: existing university starter; maintain its current architecture.
- world-rpg-template: planned independent city/neighborhood starter, copied from a reviewed revision of the university template.
- rpg-core: planned optional library of newly developed reusable modules, assets, reconstruction tools, tests and agent skills. Existing engine extraction is not required.
- yongam-rpg: first city pilot. Preserve local map evidence, repository history and public URL.

## Copy-first workflow
Copy working code rather than redesigning it. Keep each game independently runnable without a new runtime dependency on rpg-core. New generic functionality can be developed in rpg-core and selectively copied into templates or games with a small adapter if needed. Existing functionality may be copied after license review, but do not reorganize working repositories to populate the core. Record source repository, revision, license and integration changes. Prefer small reviewed patches over blanket synchronization; never overwrite regional or protected code. Test each receiving game independently. No mandatory migration, mass refactor, or repository rename.

## Compatibility contract v1
Use stable world id (lowercase ASCII, 2–24 chars) shared by SCHOOL.id where applicable, world.json, hub entry and room namespace. Manifest type is campus, neighborhood or city. Coordinates WGS84 [lon,lat]; local meters x east, z south; heights meters. Existing campus.json is the initial interchange format for compatible games, not a mandatory rewrite target. Retain actual OSM IDs and height provenance in evidence sidecars where necessary.
Keep current KRPG lifecycle hooks and server protocol for compatible copied modules. Preserve univ.passport.v1, per-world save namespaces and existing registry URLs. Shared passport across same-origin Pages is not cross-origin authentication. Never transmit private room codes to untrusted worlds. City flags must be enforced at runtime before release; a manifest alone is not enforcement.

## Implementation order
1. Create world-rpg-template by copying a reviewed university template revision with applicable licenses and notices.
2. Adapt only city-specific configuration, content, map generation and necessary runtime behavior. Keep university repositories unchanged.
3. Use the city starter to improve yongam-rpg, preserving evidence and history. Verify boot, mobile, collisions, actual map/height evidence, travel and multiplayer before deployment. Register verified worlds in hub.
4. Add newly developed reusable features and tools to rpg-core as self-contained modules with documented dependencies, examples and tests. Import them into existing games only when useful and compatible.

## Contribution and safety
Read AGENTS.md and city and reconstruction skills. Accept reviewed code, licensed imagery, public geographic facts and creative ideas. Preserve regional identity, bilingual UI, accessibility, safe gameplay, privacy and licensing. No harassment or personal records; no secrets in commits. Preserve KAIST protected graphics ownership. Record blockers and unfinished work in HANDOFF.md.

Current limitation: world-rpg-template and rpg-core are not yet accessible; current GitHub connector cannot create repositories. No runtime migration or deployment is implied by this document.

Mandatory implementation gate: [COPY-FIRST.md](COPY-FIRST.md). The WORLD template and RPG Core repositories now exist; the historical access limitation above describes the initial creation phase, not their present status. Do not refactor existing engines to enforce sharing.
