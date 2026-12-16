---
name: asc-paged-media
description: "Produce paginated HTML/CSS publications using a verified renderer, print-specific layout rules and measured PDF page checks."
---

# Paged media
Choose a local paged renderer based on required CSS features and delivery format. Browser print, WeasyPrint and dedicated paged engines differ; confirm the actual installed renderer/version and feature support with a small test. Do not promise CSS running headers, footnotes, bleed or PDF/X unless measured.
- Use semantic HTML, local assets, stylesheet and print stylesheet. Sanitize untrusted HTML, disable unnecessary JavaScript/network access and do not load remote fonts or images without permission.
- Define @page size/margins and print styles, meaningful heading hierarchy, page break controls, repeating table headings where supported, figure/caption grouping and consistent typography. Avoid screen-only widths, fixed-height clipping, viewport units and layouts that silently overflow pages. Avoid relying on color alone.
- Probe tricky features (page counters, running headers, left/right pages, backgrounds, widows/orphans, footnotes, columns) in the chosen renderer. Use documented alternatives when unsupported.
- Build a small representative proof before generating all pages. Use deterministic local assets and fonts; record exact renderer invocation, version and options, including page size and background printing. Check for browser headers/footers, scaling, missing assets and unexpected blank pages.
- Inspect rendered pages, text extraction, reading order, links, page dimensions and print preflight. Do not claim accessibility tagging, press color conversion or PDF/X if the renderer cannot prove it.
## Deliver
HTML, CSS, assets/manifest, reproducible render instructions, PDF and page-specific review report. State unsupported features and preserve the editable source.
