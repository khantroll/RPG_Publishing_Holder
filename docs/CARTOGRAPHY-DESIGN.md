# Visual reference and architecture

## Supplied reference images (December 16, 2026)
Two blue-map examples: (1) compact square map, white rectangular/circular rooms, diagonal corridor, fine blue grid, square door icons, solid blue exterior, pillars, star-like statue icons and secret-door S; (2) detailed map titled Avidiron Level 2, irregular cavern edges, varied chambers, narrow corridors, integrated room numbers, graphical key and encounter table beneath map. These descriptions are visual references, not claims of publisher provenance. The images are not redistributed in this public repo.

Our first glyph rendering looked like a digitized ASCII diagram. Target: continuous architectural spaces, solid blue surrounding rock, white floor regions, fine grid clipped to walkable space, integrated numbers without mandatory circles, oriented single/double/locked/secret doors, curved and diagonal geometry, environmental symbols, consistent legend, optional north/scale/encounter table and print legibility.

## Style families
| Target | Design | Current status |
|---|---|---|
| Classic TSR-inspired blue | Blue exterior, white floors, fine grid | classic-blue vector preview |
| Classic monochrome | Black ink, light surrounding mass | monochrome preview |
| Old-school pen and ink | Crosshatching, hand-drawn appearance | old-school-ink simple hatch |
| Parchment | Warm paper, sepia ink, subtle aging | parchment simple stipple |
| Technical schematic | Blueprint/deck plan for technological settings | technical preview |
| Tactical | Detailed readable combat terrain and grid | tactical flat schematic only |
| Modern illustrated | Rich terrain, furniture, textures, shading | Planned |

Six presets in geometry/themes.json; richer theme-specific strokes, textures, typography, symbols and illustrated terrain are planned. Use rights-cleared or original assets.

## Layer contract
- Geometry: polygons, circles, curves, floor union, holes/openings, explicit walls and doors, scale, elevation, topology.
- Semantics: stable room IDs, stairs, doors, pillars, statues, pools, portals, traps, altars, chests, cages; per-feature provenance/confidence.
- Presentation: palette, strokes, grid, texture, labels, symbol variants and legends; no change to authoritative geometry.
- Visibility: explicitly approved player regions and features; mask secret topology and metadata.
- Export: SVG/PDF/PNG and target-specific VTT after scale and visibility verification. Neutral scene JSON is not Universal VTT/Foundry.

## Existing engine
rpg-publishing/geometry/cartography.py validates finite bounds, polygons, self-intersections, circles, known feature types and unique labels; renders clipped grids and rotated symbols. symbols.json has 16 architectural/environmental symbols plus generic marker. demo.py generates synthetic fixture and six renders. Older tools/rpg.py retains source-glyph import. No automatic source-to-polygon solver, navigation engine or actual VTT adapter.

## Hybrid rendering
Deterministic floors, walls, doors, grids, labels, collision and exact clue text. Optional generated or licensed texture, decorative art/furniture, shadows and lighting clipped/composited without altering geometry. Preserve provenance. Never use unconstrained image synthesis for authoritative maps, puzzles or letters.
