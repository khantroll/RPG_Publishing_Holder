# RPG publishing v0.6 consolidation

This release candidate consolidates lessons from the completed Black Pyramid, Crypts of the Dark Ones and Disappearances in Stilldorf A/B benchmarks. It does not rebuild or modify any benchmark publication, manuscript or result package.

## Comparative evidence retained

The private comparative report records Enhanced at 28m29s (2026-12-19 17:15:50–17:44:19 CST) and Control at 1h07m12s (2026-12-20 07:02:10–08:09:22 CST). Enhanced used Sonnet 5.5 then Opus 5.5; Control used Opus 5.5. Neither run recorded tokens, cost or complete resource totals. Enhanced reported 86/86 prose blocks, 80 bookmarks, 263 links and one embedded attachment; Control reported 617/617 appendix lines, 422/447 exact sentences after documented corrections, 60 bookmarks and 210 links. Both produced 33-page PDFs and preserved first-complete outputs. These are measured benchmark facts, not general performance guarantees.

Control contributed clean-directory rebuild comparison, sentence-level explanations for non-identical source passages, and a broader browser/Poppler/pypdf/pdfplumber/PDFium validation workflow. The consolidated toolkit adds the reusable fidelity, PDF-structure and rebuild gates as opt-in utilities; browser and alternate-parser checks remain host-selected workflow integrations rather than bundled implementations.

## Release-candidate additions

- `rpg-publishing/tools/source_fidelity.py`: character-position and sentence-level comparisons.
- `rpg-publishing/tools/pdf_review.py`: closed-file searchability, ligature, navigation and attachment checks; metadata sanitization that preserves PDF structures.
- `rpg-publishing/tools/rebuild_check.py`: two fresh-directory output-tree comparison.
- `rpg-publishing/tools/handout_review.py`: per-location player map review with side-by-side crops and required verdicts, in addition to text review.
- `rpg-publishing/tools/procedural_illustration.py`: seeded, source-independent SVG ornament primitives.
- `rpg-publishing/tools/run_metadata.py`: starts timing before source analysis and records model changes, reasoning, resources and revision events when supplied.

The five affected RPG skills state only the corresponding demonstrated gates. The package manager and 19-skill pack remain unchanged in count.

## Limitations and unresolved checks

The historical runs did not establish playtest quality, PDF/UA, CMYK, bleed or PDF/X compliance, and did not provide complete token/tool/resource telemetry. The new utilities are unit-tested but are not a substitute for inspecting every page of a future publication. The release candidate must be reviewed and its package hashes validated before activation.
