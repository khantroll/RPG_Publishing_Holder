# RPG Publishing v0.3 Beta geometry review

## Scope

This milestone addresses the P0/P1 findings in the v0.3 Alpha review. It uses a rights-cleared synthetic architectural fixture; private Black Pyramid source and generated maps remain in the synchronized artifact workspace. The later RC run supersedes this report for release evidence.

## Changes verified

- Overlapping regions render through a canonical SVG union mask; contained holes are subtracted and invalid/outside/intersecting hole rings are rejected.
- Walls have stable IDs and optional adjoining region IDs. Explicit doors carry wall ID, offset, width, opening state and normal orientation; detached or out-of-range openings are rejected.
- Traversable room connections are distinct from clue connections. `adjacency()` excludes clue edges by default.
- Grid origin and spacing are validated and used by both render paths. PNG generation begins with canonical SVG generation, with a CairoSVG backend when installed and a documented Pillow fallback otherwise.
- Schema/runtime parity, malformed values, theme invariance, hole handling, door attachment and connection validation are tested.
- Optional Shapely exact union support is isolated in `geometry/boolean.py`; it was not installed automatically.

## Evidence

- Python: 3.14.2.
- Geometry tests: 22 passed.
- Private Floor 1: validation pass; geometry hash unchanged at `42af94a1908726db28b1fa78217583619f4a25f06d6d8fd90f8d777f032555fd`.
- Private output directory: `artifacts/milestones/v03-beta` in the synchronized workspace; manifest and validation report record file hashes.
- Local visual inspection: classic-blue, monochrome and parchment side-by-side preview inspected.

## Limitations

Shapely and CairoSVG were unavailable. The Pillow fallback is not claimed pixel-identical to CairoSVG. Floor 1 remains a draft referee reconstruction with unresolved scale, topology, room extents and door interpretation. No player-safe, VTT-ready or print-certified claim is made.
