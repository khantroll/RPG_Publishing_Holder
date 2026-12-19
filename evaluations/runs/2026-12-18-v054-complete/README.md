# Complete referee editions, v0.5.4

Digital proof acceptance for the three private books. Base PR #1 at 8ed9488, implementation 9e12e37. The owner approved the six-page design. No source passages, third-party illustrations, generated geometry or book files belong in Git.

## Inheritance and review

The previous agent supplied the approved six masters, original cover and creature art, manuscript digest, Chrome print pipeline, direct SVG clip children, sample checks and reference data. The independent GPT-6 reviewer rechecked the actual PR head and sample before composition. Findings led to the complete inn inset, stronger copy and destination checks, handout allowlists and corrections for System-Shock, explosion saves, attack rolls and teleport doors. The coordinator implemented the full flatplan, rebuilt polygons, map plates, illustrations, editions, separate props and audit. Final independent review checked the classic PDF and all 40 room locators, then the remaining hashes, source attachments, navigation, map evidence and neutral monochrome raster. The final reference parser also recognizes parenthesized numbers and the spelled-out inn reference found during review. A repeated Preface running title on page 3 remains above the author's own heading. No blocking findings.

## Reuse

Use Python 3.14.2 in the existing RC environment. Chrome 159.0.8154.108 prints local HTML with the flags in publish_black_pyramid.chrome_pdf. PyMuPDF 1.28.2 places the 4x pages on Letter at 612 by 792 points. Shapely 2.2.0 unions the source cells. The local fonts are Bookman Old Style, Palatino Linotype, Franklin Gothic Demi Condensed, Lucida Handwriting and Consolas for original diagrams. Font files are not distributed.

Run from the project root, with source and output paths outside Git. The first command generates maps in a fresh directory. Each output directory must be new. Inspect the classic proof before repeating with monochrome and parchment.

```powershell
$py = '.venv-rc/Scripts/python.exe'
& $py rpg-publishing/tools/complete.py $source $maps $output classic-blue
& $py rpg-publishing/tools/book_audit.py $source $maps $output classic-blue
```

Use book.py for Leaf, spread, table, document, proof sheets and closed-file checks, with design_sample.css and book.css for recurring masters. Replace complete.py's source adapter, line intervals, allowlists, locators and map conventions for a different manuscript. The adapter is deliberately locked to a known source hash. The four concluding pages are the player sheets. Only the individual verified PNGs go to players at the table. Keep all copy and attribution together for free distribution.

Classic blue uses negative-space maps and square room keys. Monochrome uses ruled white headers, outlined keys, hatched walls and a written color sequence. Parchment uses illuminated borders, round seals, stippled rock and warm stock. New decorative engravings divide short sections without adding narrative facts. Unprinted numbers 4, 26 and 29 remain unplaced. Marker 16 is a barrier in 15. Preserve the scale conflict, missing feature letters and ambiguous inn accents. The drawings establish source locations, not movement or measured scale.

## Skills applied

Both Codex packs installed with --apply and re-planned unchanged (9 and 10). All 19 structure and hash checks passed. Directly consulted packages/skills/asc-*/SKILL.md, release 0.1.0, with the following uses.

- asc-desktop-publishing, asc-book-production and asc-paged-media guided the private editable book, fixed flatplan, generated contents, folios, PDF navigation and measured Letter output.
- asc-editorial-layout and asc-print-typography informed the two-column flow, dense and short masters, embedded type roles and intact tables.
- asc-rpg-publication, asc-rpg-module-layout and asc-rpg-encounter-design informed scoped numbered headings, source-only read-aloud, mechanical emphasis and separation of additions.
- asc-dungeon-cartography and asc-adventure-validation guided polygon and wall provenance, door intervals, original evidence, scope checks and unresolved labels.
- asc-rpg-statblocks preserved Armor Type separately from AC, THAC0, spells and encounter HP. asc-rpg-handouts limited each sheet to visible text and credit. asc-rpg-art-direction kept invented imagery distinct from evidence.
- asc-print-preflight and asc-publication-review guided final PDF checks, page sheets, visual inspection, corrections and reinspection. No native Scribus, Typst, world map or VTT outputs.

## Results

Ran python scripts/package_manager.py validate and install --target codex --project . --pack PACK with and without --apply for desktop-publishing and rpg-publishing. Ran .venv-rc/Scripts/python.exe -m unittest discover -s DIRECTORY for rpg-publishing/geometry (38), rpg-publishing/tools (20) and tests (9). All passed. The pilot ZIP extraction produced identical canonical floor records. Six-page regression passed 47 passages and 345 cells.

Each final PDF has 37 pages, 76 verified bookmarks, 64 detected scoped references, 105 numeric checks against cited lines, 8 plates with 2,200 cell checks and 62 door glyphs, and four 300 ppi player PNGs compared to the final raster. Complete attachment byte comparison, contiguous source inventory, ordered body comparison and exact per-page copy checks passed. Normalization ignores whitespace and quote shape, number-badge parentheses, decorative separators, the disclaimer frame and DOS EOF. The original remains byte-exact in each PDF. Numeric evidence was supplemented by manual review, not a rules engine.

Inspected pages 1–37 in each edition on rendered sheets, with selected larger views. Corrected overflow on 7 and 25, low-contrast inn door slashes and residual cover color. Rechecked the monochrome cover and compared all other page images byte for byte. All monochrome pages had equal RGB channels at 108 ppi. No physical proof, timed user testing, playtest, accessibility certification, PDF/X, bleed or press profile assessment. No tactical or VTT integration.

Final PDF SHA-256 values

- Classic blue ec222f8b2315b609ac456fa8da98cbe4b955c01e77d93babdda7b888e75651e0
- Monochrome e289779e85c89cc783c0dac5f53500e45d325739daffbf316ce6ac9703335e92
- Parchment 7176964ec411dd292456822fc9eba49eab71a91249ea6571659cad88da06ba42
