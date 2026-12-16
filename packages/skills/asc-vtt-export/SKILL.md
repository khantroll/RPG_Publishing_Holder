---
name: asc-vtt-export
description: "Prepare reviewed map geometry and player-safe assets for virtual tabletops, with explicit scale and verified export compatibility."
---

# VTT export
Require reviewed wall/door segments, pixel dimensions, grid size/origin, units, orientation, and explicitly approved player-visible artwork. Do not export inferred ASCII glyph positions as collision geometry or claim spoiler safety from removed labels. The optional engine provides a neutral scene JSON with reviewed walls and doors; it is not Universal VTT, Foundry or Roll20 format. Use documented target-version converters only after checking schema and import behavior. Test door toggles, wall alignment, grid scale, lighting and line of sight in a disposable local scene. Strip secrets from player assets and metadata; do not upload to live games or reveal GM notes without authorization. Record unsupported capabilities and actual importer evidence.
