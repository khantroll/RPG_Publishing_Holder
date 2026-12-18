# Geometric cartography preview 0.3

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

themes.json maps names to background, walkable fill, ink, grid color and texture mode. Six presets: classic-blue (blue negative space, white floors), monochrome, old-school-ink (simple hatching), parchment (warm stippled paper), technical, tactical (flat schematic, not a detailed battlemap). The renderer clips a drawing grid to floor regions, draws explicit walls, rotates reusable semantic symbols and generates a used-symbol legend. The symbol library has 16 named architectural/environmental symbols plus a generic marker. Theme switches leave canonical JSON and clipped floor geometry unchanged. No third-party reference artwork is included.

## Known gaps and acceptance criteria

- Classic blue visual target: white continuous walkable areas, solid blue surrounding mass, fine clipped grid, clear room numbers, standard door icons, circular rooms, diagonal corridors, legend and page integration. Current proof covers those first seven visually, with page integration pending.
- Style extensions: richer theme-specific stroke widths/symbol variants, true crosshatching, aged parchment textures, modern illustrated terrain and lighting. Current themes are simple vector presets.
- Geometry: SVG uses a real union mask for overlapping regions and subtractive interior holes. Exact area/boolean queries are available through optional Shapely (`geometry/boolean.py`) when installed; this checkout does not install it automatically. Polygon/circle primitives are not a CAD or navigation engine.
- PNG previews generate the canonical SVG first. CairoSVG is used when installed; Pillow is a documented local fallback for environments without CairoSVG and is not claimed as pixel-identical to the SVG backend.
- Player maps and VTT: require explicit approved visibility masks, secret topology handling, scale and target-specific import tests. This renderer intentionally provides neither. Do not treat draft geometry or drawing grid as playable.
- Native agent trials and independent map accuracy tests pending. SVG uses no network or external assets. PNG rendering, if desired, uses a separate local SVG renderer.
