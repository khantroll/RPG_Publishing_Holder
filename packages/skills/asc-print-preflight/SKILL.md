---
name: asc-print-preflight
description: "Inspect exact publication PDFs against printer requirements for page boxes, bleed, fonts, image resolution, color and requested PDF standards."
---

# Print preflight
## Contract
Obtain printer specification: trim, bleed, safe zone, binding/folds, single pages vs spreads, PDF/X variant if any, ICC output intent, ink limits, spot colors, image resolution, marks and transparency rules. If unknown, perform generic checks and label vendor compliance unverified. Never guess a universal CMYK profile, bleed or DPI.
## Inspect exact output
- Record path, checksum, page count, PDF producer/version. Inspect MediaBox, TrimBox, BleedBox and CropBox as appropriate; compare actual dimensions and box relationships to spec. Check intended edge artwork reaches bleed, live content respects safe area and marks do not intrude.
- Use available PDF inspection tools (for example pdfinfo, pdffonts, pdfimages, renderer and dedicated preflight tools) with version-appropriate syntax. Inspect font embedding and substitution, effective image resolution at placed size, color spaces/spot separations, output intent, transparency, overprint, ink coverage and links/annotations when required. Image PPI is not printer DPI.
- Render all pages, inspect clipping and missing glyphs/assets, page order and intentional blanks. Validate required PDF/X variant with a suitable validator; generic PDF syntax or successful rendering alone is insufficient. Do not confuse PDF/A validation with PDF/X.
- Convert colors or flatten transparency only according to the supplied workflow; preserve originals and compare proofs. Do not blindly rasterize pages, remove accessibility structure or add crop marks.
- Confirm extracted text contains no unintended Unicode ligatures or replacement characters, required text is searchable, and bookmark destinations resolve to the intended pages. When a review copy is sanitized, compare page count, bookmarks, links and embedded-file digests with the original.
## Report
For each requirement record expected, observed, method/tool version and pass/fail/untested/not applicable. Block final press-ready claims on critical failures or unknown required checks. Re-export from editable source, re-run all relevant checks on the new checksum, and deliver the report with a proof. Do not send to press without user authorization.
