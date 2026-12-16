# Black Pyramid RPG publishing pilot 2 — 2026-12-16

Pack commit d281d74a297adeebf3005e6005db413069879eda; engine commit 1b4e0578362b1ea5351485972a63c3ecd4bd0796. Private user-supplied 1992 AD&D module by R.J.H.A. Broekman / Tsyrfonalin Sa Innai. Source, PDFs, map data and handouts delivered privately; not republished here. Author's complete-text, attribution and free-distribution conditions retained.

## Observed results
- 24-page redesigned preservation core, five referee supplement pages (29 total). Exact non-whitespace character sequence matched all 47,091 source characters in extracted core text. Two original read-aloud passages boxed; original stat/riddle paragraphs restyled; supplemental Room 24 creature block and progression reference. 96 bookmarks; no out-of-range internal link destinations.
- Four vector floor maps; 37 printed numeric markers; eight SVGs (classic blue and mono). Original ASCII retained. Source glyph rows and hashes preserved. Adjacent glyph joins are a rendering convention, not certified wall geometry; double strokes can look ladder-like. Scale, door orientations, navigable topology and player visibility not certified. Inn maps remain ASCII.
- 39 keyed encounters. Three described IDs (4, 26, 29) lack printed map numerals; 16 is a map-only barrier described in room 15. Nine explicit clue/teleport edges; no dangling endpoints. No reachability/softlock analysis.
- Four private player props: letter, diary, teleportation spell, six-color banner. Diary's DM-only date aside omitted from player copy (retained in core); color names added as accessibility aid. DM chooses when to share.
- Five engine unit tests passed on local copy; committed test file identical, engine nonblank lines identical (one blank-line difference). All four unreconciled maps rejected by VTT exporter; synthetic reviewed geometry accepted by neutral JSON export and out-of-bounds geometry rejected. No actual VTT import.
- Render contact sheets reviewed for core, supplement and handouts. Fixed stranded inn diagram by tightening local style; removed DM date aside from diary prop. Some sparse section endings remain. No full-size print proof.
- Independent native agent comparison, package installation tests, world renderer, source-reconciled room polygons, player maps, target VTT adapter, generated illustration and native Typst/Scribus remain pending.

## Disposition
Functional preview, not measured quality uplift or print certification. Next: source-reconciled geometry and orientation review, explicit player-visibility masks, version-specific VTT adapter/import test, reusable semantic layout/handout generator, independent agent comparison and native runtime tests. No third-party module or excerpts committed.
