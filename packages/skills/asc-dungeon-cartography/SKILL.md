---
name: asc-dungeon-cartography
description: "Transcribe ASCII or scanned dungeon maps into provenance-bearing coordinates, validate labels and geometry, and render deterministic referee and reviewed player maps."
---

# Dungeon cartography
Capture original rows or image and hash; preserve whitespace, ragged rows, coordinate origin, glyph legend and source scale. Label numbers, wall marks, doors, features, stairs and portals without inventing meaning for unknown symbols. Reconcile each room with the keyed descriptions and report duplicates, missing labels and ambiguities. The ASCII importer in rpg-publishing/ is a glyph-coordinate transcription, not a room polygon or collision model. Do not snap or close gaps without evidence. Trace surveyed walls/doors as explicit segments only after review, with source references and confidence. Render SVG using stable coordinates and a style independent of geometry. For player output explicitly whitelist visible areas and features; hiding labels does not hide secret room topology. Keep unreconciled maps referee-only. Verify floor links, scale, room labels, special features and export bounds; keep original evidence beside the redraw. Never infer tactical grid spacing from character aspect ratio.
