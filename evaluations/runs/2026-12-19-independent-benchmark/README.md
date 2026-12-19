# Independent adventure publication benchmark

An isolated worktree based on main at 6b136fd tested a second adventure without importing any existing title's source, maps, builder, parser or keyed data. The two local skill packs, repository conventions and existing render dependencies were reused. The editable manuscript, source comparisons, geometry, artwork, private publishing script, proofs and manifest stay outside Git. No existing milestone was changed.

## What generalized

The new module in rpg-publishing/tools/folio_press.py accepts an ordered collection of Page objects with trusted HTML, expected headings, explicit destinations, optional map paths and an optional full player text allowlist. compile_book uses an isolated local Chrome print, places the result on Letter pages and adds PDF navigation. audit reopens the delivered file and fails on copy, font, page, anchor, link, handout or map errors. Browser printing is for trusted local input only. Images, headings, data and HTML escaping are the caller’s responsibility.

reconstruct encodes horizontal runs of opaque indexed drawings in SVG. An exact RGB round trip through CairoSVG checks transcription. It does not identify architectural features. map_check matches each expected placement to a separate embedded RGB image and compares the rendered crop with the input. The error bound combines an absolute limit with the error of blank paper. A sparse drawing hidden under a white rectangle must fail even if most of the image is white. This test is intended for diagrams on white paper. It is not a semantic check of labels or doors.

The independent fixture needed a private adapter for legacy file interpretation, collation, encounter scope, keyed layouts, locally drawn artwork, plan interpretation and player-safe extraction. The adapter is neither a new universal parser nor a change to an existing adventure builder. There were no new runtime dependencies.

## Application of project skills

Package manager validation succeeded for 19 of 19 packages. Both Codex installations were read back unchanged (9 and 10). The following version 0.1.0 instructions were consulted directly under packages/skills/<name>/SKILL.md.

- asc-desktop-publishing and asc-rpg-publication governed source inventory, provenance, output selection and private retention.
- asc-book-production and asc-paged-media informed the fixed print sequence, full-page proofs and live contents links.
- asc-editorial-layout and asc-print-typography led to a display, body and label hierarchy, stable line breaks and checks on embedded fonts and extraction.
- asc-rpg-module-layout, asc-rpg-encounter-design and asc-rpg-statblocks informed local key scopes, side-by-side rules tables and separation of conflicting manuscript values.
- asc-rpg-art-direction separated editorial ornaments and illustrations from map evidence.
- asc-dungeon-cartography guided lossless transcriptions and individually reviewed redraws. asc-world-cartography ruled out inventing unsupported geography.
- asc-rpg-handouts restricted excerpts to explicit source ranges checked after rendering.
- asc-adventure-validation informed route, trap and reward checks. asc-publication-review and asc-print-preflight required preserved first proofs, closed-file checks and visual inspection. No Scribus, Typst, virtual tabletop or printer-specific workflow was used.

## Evidence and limits

The Windows environment used Python 3.14.2, local Chrome 159.0.8154.108 at four times final scale, PyMuPDF 1.28.2, Pillow 12.3.0 and CairoSVG 2.9.1. Exact file hashes and dated source records are in the private manifest and QA files.

All 28 final pages were inspected on rendered sheets with selected enlarged checks. Seventeen source ranges and five supplements matched PDF extraction after whitespace removal. The closed PDF had eight embedded font faces, 89 outline targets, 50 internal links and eight checked diagram placements. All previews and two player-image exports matched fresh rasterizations. The first complete proof was retained before review. Corrections included link ambiguity, text duplication, a font substitution, omitted map captions and an inaccurate hazard summary. Independent read-only review checked those corrections and identified the sparse-map and repeated-image test gaps. Regression coverage now exercises both.

This is one private digital proof. It does not establish arbitrary file format support, rule correctness under every play path, press certification or redistribution rights.

## Reproduce the public checks

```text
python scripts/package_manager.py validate
python scripts/package_manager.py install --pack desktop-publishing --target codex --project . --apply
python scripts/package_manager.py install --pack rpg-publishing --target codex --project . --apply
python scripts/package_manager.py install --pack desktop-publishing --target codex --project .
python scripts/package_manager.py install --pack rpg-publishing --target codex --project .
python -m unittest discover -s rpg-publishing/tools -p test_folio_press.py
python -m unittest discover -s rpg-publishing/tools
python -m unittest discover -s rpg-publishing/geometry
python -m unittest discover -s tests
```

Six focused tests passed. Full discovery passed 13 tool, 37 geometry and 9 package tests, 59 total. The pre-existing fitz import produced a deprecation warning. Private reproduction requires the separately retained assets and adapter. See the private delivery README for those commands.
