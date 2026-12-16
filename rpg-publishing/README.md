# RPG publishing — preview 0.1
Install the instruction pack with the existing manager:

```sh
python scripts/package_manager.py install --target codex --project /path/to/project --pack rpg-publishing
python scripts/package_manager.py install --target codex --project /path/to/project --pack rpg-publishing --apply
```

Use target claude or generic as needed. Select desktop-publishing methods as appropriate. The optional tools under this directory must be invoked separately; pack installation does not install or execute them.

- [asc-rpg-publication](../packages/skills/asc-rpg-publication/SKILL.md): Coordinate a source-faithful tabletop RPG publication with separate referee and player artifacts, map validation, ruleset-aware layout and release review.
- [asc-rpg-module-layout](../packages/skills/asc-rpg-module-layout/SKILL.md): Design referee-friendly RPG adventures with keyed encounters, read-aloud boxes, traps, treasure, stat blocks, tables and cross-references while preserving source rules.
- [asc-dungeon-cartography](../packages/skills/asc-dungeon-cartography/SKILL.md): Transcribe ASCII or scanned dungeon maps into provenance-bearing coordinates, validate labels and geometry, and render deterministic referee and reviewed player maps.
- [asc-world-cartography](../packages/skills/asc-world-cartography/SKILL.md): Produce consistent regional, wilderness, city and hex maps with source-grounded scale, routes, geography and separate referee overlays.
- [asc-rpg-statblocks](../packages/skills/asc-rpg-statblocks/SKILL.md): Format creature, NPC and hazard statistics according to the source RPG edition without inventing values, converting mechanics or importing incompatible rules.
- [asc-rpg-encounter-design](../packages/skills/asc-rpg-encounter-design/SKILL.md): Organize or design playable encounters with edition-specific mechanics, information boundaries, player choices and consequences.
- [asc-adventure-validation](../packages/skills/asc-adventure-validation/SKILL.md): Check scoped encounter references, map labels, clues, keys, gates and transitions; report uncertainties and do not silently repair the adventure.
- [asc-rpg-handouts](../packages/skills/asc-rpg-handouts/SKILL.md): Produce separate printable player letters, diaries, puzzle clues and other props from approved source passages without leaking referee-only information.
- [asc-rpg-art-direction](../packages/skills/asc-rpg-art-direction/SKILL.md): Set a coherent original RPG illustration and map style while preserving source facts, rights, clues, legibility and navigation.
- [asc-vtt-export](../packages/skills/asc-vtt-export/SKILL.md): Prepare reviewed map geometry and player-safe assets for virtual tabletops, with explicit scale and verified export compatibility.

The first implementation is deliberately conservative: preserve source glyphs and coordinates, keep uncertain maps referee-only, distinguish dependencies from routes, never convert rules implicitly, and gate VTT geometry on human review. See tools/ and tests/ for executable scope. Third-party modules and artwork are not bundled. Native agent comparisons, world rendering and actual VTT import tests remain pending.

## Recorded pilot

[Black Pyramid RPG publishing pilot 2](../evaluations/runs/2026-12-16-black-pyramid-rpg/README.md): 29-page proof, four glyph-derived vector floor maps, four private props and five passing local engine unit tests. Map geometry and actual VTT import remain unvalidated; source and outputs retained privately.

## Geometry and theme renderer

[Geometric cartography preview 0.2](geometry/README.md) adds polygon/circle floor regions, six vector themes and 17 reusable symbols independent of geometry. See [local theme pilot](../evaluations/runs/2026-12-16-cartography-themes/README.md). Source-glyph importer retained; private reconstruction is a referee draft only.
