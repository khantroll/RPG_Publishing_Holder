---
name: asc-publication-review
description: "Review rendered publications page by page for content fidelity, layout defects, readability, accessibility and delivery acceptance."
---

# Publication review
Use independent checks after rendering; a successful build or attractive cover is not acceptance.
1. Freeze approved copy, asset/rights inventory, layout requirements and output checksum. Record renderer/version and expected page count or structure.
2. Extract text and compare against approved source, allowing documented normalization (hyphenation/ligatures/reading order). Verify tables, numbers, names, dates, captions, links, credits and page references. Flag suspected omissions; do not rewrite source facts silently.
3. Render every page to images at useful resolution. Review thumbnails for rhythm and blank pages, full pages for hierarchy, and details at actual size or magnification for overflow, clipping, missing glyphs, crop, legibility, alignment and artifacts. Check facing spreads, running heads, folios, widows/orphans, and figures/captions. Record page/location and severity.
4. Check semantic reading order, contrast, document language, meaningful alt text, navigation and accessibility tags when required and supported. Test digital and printed proofs separately. Use asc-print-preflight for vendor-specific physical and PDF standard requirements.
5. Repair source, rerender and retest changed and adjacent pages plus global pagination/references. Preserve before/after evidence; avoid unbounded revisions, and report a blocker if the renderer or source is unavailable.
6. On the closed PDF, compare bookmarks (including destinations), link annotations and embedded-file names/digests before and after any metadata sanitization. A review copy that loses these structures fails acceptance.
7. Run character-position and sentence-level source comparisons and retain the explained-difference report; inspect every rendered page rather than sampling only representative pages.
## Acceptance
List each deliverable and its checksum, pages inspected, defects fixed, remaining critical/major/minor findings, checks not run and release disposition: accepted for specified purpose, proof only or blocked. No claim of complete visual inspection or compliance without actual evidence.
