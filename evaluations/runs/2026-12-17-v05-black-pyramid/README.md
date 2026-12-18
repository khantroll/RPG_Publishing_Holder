# v0.5 Black Pyramid source collection

The verified private publishing ZIP supplied source-grid JSON/SVG traces for Pyramid Floors 1–4 and the complete original manuscript. This milestone adds deterministic tooling to preserve those sources, produce four-style map outputs, and build three private text editions without committing third-party source text or generated publications.

## Evidence and limitations

- Source manuscript SHA-256: `a1c422ab23af901f69ff6e60b87fa13299f8c568c85b3042b13130ba02f26fd9`.
- Source-grid traces are retained as the strongest map evidence.
- Canonical floor JSON is polygonized from the recovered pilot SVG wall networks and retains explicit traced walls. Room semantics, physical scale, navigation, physical adjacency and player-map safety remain unresolved where source evidence is insufficient.
- The private source-fidelity report lists unresolved room, door, glyph, scale and topology questions, including Floor 1 and inter-floor links.

## Validation

Repository-local `.venv-rc`: geometry/collection tests 37/37, RPG tool tests 5/5, package tests 9/9, four floor canonical maps validated, compilation and `git diff --check` passed. Private edition PDFs were text-extracted with PyMuPDF and inspected at print-size page dimensions.

Private outputs are under `D:\AgentDevelopment\Projects\RPG_Publishing_Holder\artifacts\milestones\v05-complete-black-pyramid` and are recorded in its manifest. Three PDFs preserve the complete source text and author attribution, with additions marked as editorial or reconstructed.

## Project skill application

The repository package manager validated all 19 managed skills and installed the desktop-publishing and RPG-publishing packs into the ignored project-local `.agents/skills/` directory. The applicable skills were read before this correction and used as follows:

- `asc-desktop-publishing`, `asc-editorial-layout`, `asc-print-typography`, `asc-paged-media`, `asc-book-production`: selected editable HTML/CSS, page styles, typography roles, paged rendering, section structure, folios and bookmarks.
- `asc-print-preflight`, `asc-publication-review`: checked page size/count, extracted text, fonts, bookmarks, hashes and visual comparison sheets. Vendor-specific PDF/X, bleed, ICC and press checks remain unverified because no printer contract was supplied.
- `asc-rpg-publication`, `asc-rpg-module-layout`: kept original text separate from editorial cartography, retained referee-only status and preserved source attribution.
- `asc-dungeon-cartography`: preserved source grids, traced recovered wall segments, polygonized regions, attached only valid door intervals and retained unresolved glyphs as uncertainty.
- `asc-rpg-statblocks`, `asc-rpg-handouts`, `asc-adventure-validation`: reviewed as guardrails; no stat blocks, player handouts or reachability certification were invented in this source-collection milestone.
- `asc-rpg-art-direction`: kept four theme treatments independent of canonical geometry and preserved source evidence rather than copying proprietary marks.

## v0.5.2 final publication correction

- `AGENTS.md` now requires package validation/install, direct `SKILL.md` reading when runtime discovery is unavailable, and evidence of concrete skill application before publishing or cartography work.
- Private milestone `v052-final-publication-r3` contains editable HTML/CSS, three 37-page searchable PDFs, four representative full-resolution PNG previews per edition, revised inn trace JSON, and `pdf-validation.json`.
- Strict fidelity checks compare 14,469 source tokens in order and require exactly one occurrence. Classic, monochrome and parchment all pass with zero missing/reordered/duplicated source sequences.
- Structured pages use semantic contents, encounter headings, read-aloud styling for explicitly quoted passages, source-derived stat tables, integrated maps, page numbers and basic bookmarks. No mechanics were converted and no stat values were invented.
- The manuscript did not identify a separately approved player handout; the output records that limitation rather than promoting incidental quoted text. Inn maps now preserve explicit wall, door and feature glyph traces, but do not infer closed floor regions or navigation from ASCII spacing.
- Actual visual inspection covered representative title/contents, dense encounter, map and handout pages in the classic edition; the same deterministic layout was generated for all three themes. Generic page dimensions/fonts/bookmarks were inspected. PDF/X, ICC, bleed, printer safe zones, accessibility tags and press readiness remain unverified without a printer contract.
