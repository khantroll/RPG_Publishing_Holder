# Black Pyramid desktop publishing pilot — 2026-12-16

Skill pack revision: 7acac07eb6f08f562199cea5edec2d200fc41ca2. User-supplied 1992 AD&D module by R.J.H.A. Broekman (Tsyrf), 62,470 bytes, 10,681 whitespace-delimited words; source SHA-256 a1c422ab23af901f69ff6e60b87fa13299f8c568c85b3042b13130ba02f26fd9. Source and complete outputs delivered privately to user, not committed to avoid republishing the third-party module. Author requires complete text, attribution, and free distribution. No edition conversion or copyediting.

## Method

Single-author paired rendering exercise: shared semantic HTML transformation, internal links and content checks; plain single-column control versus styled two-column encounter pages, section breaks, running headers, cover and larger appendix maps. Python, WeasyPrint 68.0, PyMuPDF, EB Garamond and DejaVu fonts. Native Typst/Scribus unavailable; use paged-media fallback. Full source retained rather than meeting arbitrary 12-page target. Not an independent agent baseline or blinded test; no measured model uplift.

## Observations

| Check | Control | Method |
|---|---|---|
| Pages | 25 | 24 |
| Non-whitespace source/extracted characters | 47091/47091 | 47091/47091 |
| Exact non-whitespace character sequence | Pass | Pass |
| Page size | 612 x 792 pt | 612 x 792 pt |
| PDF bookmarks | 91 | 91 |
| Internal link annotations; destination page range verified | 25 | 26 |
| Text outside review bounds | 0 | 0 |
| Replacement glyphs | 0 | 0 |
| Font embedding | Not checked separately | 6/6 embedded |

Final method PDF SHA-256: 9f3fe99207c3e4d8c390067a16842761c893e381e6845ef1cb382907d853f661. Control PDF SHA-256: dfd8bd22cb13f9c9b3a9fe4cc896aebeb748be940a43e5cf53c3f7af79833a10.

All styled pages reviewed as contact sheets, not full-size physical proofs. First pass separated table headings and left map legend alone; grouping tables and tightening map layout fixed these. Corrected two automatic links that confused inn room numbers with pyramid room numbers; checked text and destinations again. Original ASCII maps preserved, not interpreted or redrawn. Small inline monospaced material and sparse section endings remain limitations.

## Disposition

Desktop publishing, editorial layout, print typography, paged media, and review exercised; book production and generic print preflight partially exercised. No printer specification, PDF/X validation, CMYK/output intent requirement, accessibility tagging validation, or physical print proof. Screen/home-print proof only. Native Typst, Scribus, independent baseline/assisted CLI runs and pack installation tests remain pending. Do not change package validation status based on this pilot alone. Follow-up: native Typst build, contextual link checks, improved readable map treatment, full-size independent review and matched independent agent runs on rights-cleared fixture.
