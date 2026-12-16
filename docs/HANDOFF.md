# Project continuity handoff — 2026-12-16

## Goal
Build a reproducible agent-assisted tabletop RPG publishing toolkit, capable of turning old ASCII/text adventures or new manuscripts into polished editable referee publications, player props and eventually player-safe tactical/VTT maps. Start with classic AD&D and system-neutral layouts, expand to other rulesets and aesthetics. CampaignConsole integration is a future possibility, not a dependency.

## Where we stopped
The user created RPG_Publishing_Holder because conversational context was lost during the geometry phase. The original catalog already contained geometry preview 0.2 and the theme pilot. The next step is NOT recreating the theme renderer.

| Source commit | Work |
|---|---|
| 7acac07eb6f08f562199cea5edec2d200fc41ca2 | Nine DTP portable skills |
| 45dfb8a180d6d262d324bc4f4f648d46f6fb99d0 | First Black Pyramid DTP pilot |
| d281d74a297adeebf3005e6005db413069879eda | Ten RPG publishing skills |
| 1b4e0578362b1ea5351485972a63c3ecd4bd0796 | Glyph tools, schemas, styles and tests |
| 79ed248fc9d73351e7c71fda76ac461797e56e3b | Second Black Pyramid pilot |
| 108961c5b68353961c042b6804444efce6c62e2c | Geometric renderer, theme presets, symbols and pilot |

Source catalog is private; IDs are provenance, not guaranteed public links. Holder contains 19 relevant packages, not the unrelated 16. Manager, manifest and package tests adapted for subset. No changes to source catalog.

## Decisions
1. Text and edition fidelity before cosmetic polish; preserve author credit, license, full source and distinguish additions.
2. Separate geometry, semantics, presentation, visibility and exports. Never let image generation move doors or invent corridors.
3. Classic blue is negative-space design, not merely blue ASCII strokes. Theme changes must not alter geometry, features or topology.
4. Use reusable local vector symbols, grids and layout components; generated illustration only for optional decorative assets.
5. DM and player artifacts are separate; player maps must hide secret topology, not just labels. Never treat unreviewed glyphs as collision geometry.
6. Functional proof is not independent agent-performance comparison.

## Resume
Run the package, glyph and geometry tests and the synthetic six-theme demo. Inspect actual SVG/PNG renders and check geometry invariance. Proceed with Phase 1 in ROADMAP.md. Use private Black Pyramid source only if available locally; do not invent source maps if missing. No new development was attempted in the holder transfer.
