# Ordered development backlog and acceptance gates

## Phase 0 — baseline (implemented upstream)
- [x] Nine desktop publishing and ten RPG skills.
- [x] Glyph coordinate importer, SVG preview, scoped references and dependencies.
- [x] Polygon/circle map schema, explicit walls, 17 symbols, six themes.
- [x] Synthetic fixture, five glyph tests and eight geometry tests reported passing upstream.
- [x] Two Black Pyramid pilots and one theme pilot.
- [ ] Re-run package/tool/geometry tests in holder and render demo; record actual evidence.

## Phase 1 — geometry correctness (release candidate)
- [x] Explicit wall/door opening semantics, optional units, per-feature source spans and review confidence.
- [x] Label collision checks and intentionally invalid orientation/metadata fixtures.
- [x] Floor union/holes for SVG winding-rule rendering, Shapely-backed exact union validation, robust overlap/hole validation, and door-to-wall interval attachment/orientation.
- [x] Explicit adjacency and traversable links separate from clue dependencies, plus Shapely-backed physical door adjacency; do not assume all areas reachable.
- [x] Synthetic fixtures for overlapping, holed, architectural, disconnected/link-separated and calibrated-grid geometry; reconstruction review remains source-specific.
- Acceptance: stable geometry hash; verified source/render correspondence, no unintended openings or overlaps; intentional invalid fixtures rejected. No VTT claim without review.

## Phase 2 — visual refinement
- [x] Classic blue: solid exterior, white continuous floor, clipped fine grid, integrated labels, oriented doors, curves/diagonals, semantic symbols and generated key. Add page-level north/scale/key integration where source metadata supports it.
- [x] Monochrome crosshatching, parchment texture, technical patterning, theme-specific widths, symbol variants and typography.
- [x] Verify print readability and monochrome at intended publication resolution with synthetic and Floor 1 side-by-side renders.
- [ ] Modern illustrated terrain/furniture/shadows with rights-cleared assets; tactical preset remains distinct from actual illustrated battlemap.
- Acceptance: side-by-side renders, identical geometry and feature coordinates, actual visual review. v0.4 evidence is recorded in `evaluations/runs/2026-12-17-v04-style-engine/README.md`; illustrated terrain and encounter-table composition remain pending.

## Phase 3 — private Black Pyramid reconstruction
- [x] Reopen complete ASCII maps and descriptions, verify hash; preserve source-grid JSON/SVG traces privately.
- [ ] Resolve Floor 1 door orientations, room 8 boundary, unlabeled detail glyphs, scale; reconcile 4/26/29 and marker 16 without inventing answers.
- [x] Trace source-grid locations for Floors 2–4 and all recovered inn maps; record confirmed/inferred/unresolved geometry.
- [x] Generate referee map collection in classic blue, mono, parchment and technical styles from polygonized recovered wall traces, with source-grid evidence beside canonical JSON.
- Acceptance: every door, region and marker reviewed against source; unresolved issues documented, no certified topology if ambiguous. v0.5 source-fidelity report records the remaining review gates.

## Phase 4 — publication and play aids
- [x] Preserve the complete source text and author attribution in three private searchable HTML/PDF edition proofs; additions are marked editorial or reconstructed.
- [ ] Reusable semantic module parser/generator: read-aloud, DM notes, trap/treasure, stat blocks, tables, handouts, timelines, references, quick sheets.
- [ ] Full adventure state validation: keys, consumable clues, gates, routes, softlocks; report contradictions rather than rewrite.
- [ ] Verify source fidelity, navigation, clue accuracy, spoiler separation and legibility. Expand edition templates only with rules provenance.
- [ ] Native Typst/Scribus and printer preflight trials when available.
- [x] v0.5.2 structured HTML/CSS referee publication proof with strict source-token fidelity, semantic encounter/stat layouts, source-supported handout review, contents/bookmarks and representative page previews. Full player-safe handouts, reachability certification and vendor-specific press preflight remain gated on approved content/specifications.

## Phase 5 — player maps and VTT
- [ ] Explicit region/feature masks and secret topology/metadata audit.
- [ ] Reviewed scale, grid, walls/doors and lighting; neutral scene negative tests.
- [ ] Version-specific Foundry/Universal VTT adapter, actual local import (alignment, doors, line of sight, grid).
- [ ] World/wilderness/city/hex engine, optional CampaignConsole integration, illustrated workflow.
- [ ] Independent baseline/assisted agents with matched tools and fixtures; compare correctness, time/cost and visual quality.

Each milestone: focused tests, visual evidence, versions, hashes, limitations and progress-log update. Use synthetic rights-cleared public fixtures. Do not claim measured uplift from single-agent pilots.

## Infrastructure pilot (Citadelraven)
- [x] Private Forgejo pull mirror of this repository (`main` parity checked).
- [x] Private artifact sync, workstation to server, verified with a synthetic file.
- [x] Independent Forgejo backup and repository test restore (one-off; full application restore not tried).
- [x] Restore private Black Pyramid source, pilot outputs and reference images and verify hashes (later Floor 1 draft and six-theme renders still missing).


## Independent publication benchmark - 2026-12-19

Completed the private digital proof and added reusable HTML page, diagram and closed-PDF checks on crypt-independent-benchmark (4f8c1c9, 0a2fef9). See evaluations/runs/2026-12-19-independent-benchmark/README.md for the commands and limits of the 59-test run. Review the isolated toolkit changes before adoption. File-specific import, design, source reconciliation and manual cartographic decisions stay with each private edition. The benchmark does not change previous milestones or start VTT work.
