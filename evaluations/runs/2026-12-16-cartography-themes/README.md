# Cartography theme pilot — 2026-12-16

User supplied two classic blue-map examples privately. Visual analysis: negative-space solid blue, white floors, fine clipped grids, oriented symbols, integrated labels, varied room geometry and graphical legends. Reference images not committed.

Local proof uses original synthetic fixture (six rooms, circular chamber, diagonal passage), one canonical geometry record across six vector styles. Geometry SHA-256: 53b7aa293b7c24770fba1a2e6231dd90f814cb87b9059b1ac9ed21f1c98162b1. Eight local tests pass (geometry invariance across themes including identical clip paths; bounds; self-intersection; duplicate labels; invalid circle; actual-feature-only legend; escaped labels; unknown symbol). Visual inspection of six PNG renders found faint numbers in first pass because of unsupported paint-order; removed the overpainting and confirmed readable numbers. Added outline treatment to non-blue themes. PNGs generated using CairoSVG 2.8.2, not required for SVG generation.

Private Black Pyramid Floor 1 interpretive draft uses original ASCII row positions and a manually traced outer floor, wall segments, door/cage symbols and eight numbered markers. Three styles rendered. Door orientation, room 8 boundary, unlabeled detail glyphs and physical scale unresolved; not certified topology or complete cartography, remaining floors not reconstructed. Source module and map draft delivered privately, not committed. No player map or VTT export attempted. Full style pack, world maps, illustrations and measured native agent uplift remain pending.

The code and fixture are a proof of architecture, not proof of automatic reconstruction or professional print quality.
