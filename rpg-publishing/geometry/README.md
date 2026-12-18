# Geometric cartography preview 0.4

This optional renderer is a second path, not a replacement for the existing source-glyph importer. Its canonical map JSON records polygon/circle regions, overlapping floor regions, interior holes, explicit architectural walls, door intervals/openings and orientations, positioned semantic symbols, room labels and explicit room connections. Coordinates are drawing units unless a `scale` object is explicitly present; `grid_origin` and `grid` control calibrated drawing-grid placement. Per-element provenance uses `confirmed`, `inferred` or `unresolved`; a status string does not establish physical scale, topology, or actual human approval. All outputs are referee-only.

## Run

```sh
python rpg-publishing/geometry/demo.py output/maps
python rpg-publishing/geometry/cartography.py output/maps/synthetic.json output/map.svg --theme classic-blue
python rpg-publishing/geometry/render_png.py output/maps/synthetic.json output/map.png classic-blue
python -m unittest discover -s rpg-publishing/geometry -v
```

The existing glyph importer remains under tools/. A human or agent must trace geometry explicitly from source evidence; no general ASCII-to-polygon solver is claimed. Use schemas/geometric-map.schema.json as interchange guidance; runtime validation enforces bounds, finite numeric values, polygon area and self-intersections, contained/disjoint holes, circle bounds, architectural door intervals, known feature types, unique labels and connection endpoints. `adjacency()` reports explicit traversable room links separately from clue dependencies. Keep trusted theme and symbol JSON local; do not accept arbitrary SVG fragments from untrusted input.

## Theme and symbol layers

themes.json maps names to independently configurable background/floor treatments, wall and grid widths, typography, texture, borders, legend colors, symbol scale and symbol variant. The four v0.4 publication styles are classic-blue, monochrome, parchment and technical; old-school-ink and tactical remain compatibility presets. The renderer clips a drawing grid to floor regions, draws explicit walls and independent wall openings, rotates reusable semantic symbols, distinguishes door type/state and generates a graphical legend. The symbol library has 16 named architectural/environmental symbols plus a generic marker, with theme-specific variants in symbol_variants.json. Theme switches leave canonical JSON, room dimensions, wall positions, door locations and feature coordinates unchanged. No third-party reference artwork is included.

## Known gaps and acceptance criteria

- Classic blue visual target: white continuous walkable areas, solid blue surrounding mass, fine clipped grid, clear room numbers, standard door icons, circular rooms, diagonal corridors, legend and page integration. Current proof covers those first seven visually, with page integration pending.
- Style extensions: richer illustrated terrain, lighting and publication-table integration remain future work. v0.4 provides configurable vector treatments, monochrome hatching, parchment texture, technical patterning, theme symbols, borders, legends, titles, north arrows and scale bars when supported by source metadata.
- Geometry: SVG uses a nonzero-winding clip path for overlapping-region union and reversed interior-ring subtraction. Exact area/boolean queries are available through optional Shapely (`geometry/boolean.py`). Polygon/circle primitives are not a CAD or navigation engine.
- Production PNG export generates the canonical SVG first and rasterizes it with CairoSVG in the supported RC environment. Pillow is used only to inspect dimensions in tests; there is no simplified PNG fallback.
- Player maps and VTT: require explicit approved visibility masks, secret topology handling, scale and target-specific import tests. This renderer intentionally provides neither. Do not treat draft geometry or drawing grid as playable.
- Physical/navigation adjacency remains limited to declared links plus geometric checks; it is not a full pathfinding or CAD engine. Black Pyramid Floor 1 remains an inferred referee-only draft with unresolved source details. SVG uses no network or external assets.
