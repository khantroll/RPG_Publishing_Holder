---
name: asc-scribus
description: "Create and revise editable Scribus publications with master pages, named styles, linked text frames, packaged assets and verified PDF export."
---

# Scribus production
## Environment and inputs
Check installed Scribus version, supported document format and scripting interface. Use the installed version's Scripter documentation; do not assume system Python can import the Scribus module or that a headless exporter exists. If unavailable, provide a layout plan or explicitly labeled alternative, not a fabricated SLA.
- Keep a versioned .sla source and local assets; never overwrite a supplied original. Use licensed available fonts and relative/portable asset paths where supported. Do not run macros or scripts embedded in untrusted files.
- Establish trim size, facing pages, units, confirmed bleed, margins, guides, layers and master pages. Create named paragraph/character styles and object/frame identifiers.
## Build
1. Create a minimal test document and confirm save, reopen and PDF export on the installed version before batch automation. Use documented Scripter methods only; check coordinate conventions, page selection and units.
2. Populate text and image frames, link text frames in reading order, apply styles, preserve content and caption IDs. Use appropriate image scaling/cropping and check effective resolution.
3. Check text-frame overflow, missing image links/fonts, unintended blank pages and clipping. Review all pages and the master-page overrides. Save under a new revision.
4. Use Scribus preflight and export settings appropriate to the printer; verify resulting PDF with independent checks. Do not assert PDF/X, CMYK or bleed compliance solely because an export preset was selected.
## Deliver
Editable SLA, linked asset package/inventory, font list (not unlicensed font files), PDF, reproduction instructions including exact version, preflight evidence and unresolved findings. Confirm source reopens from a clean staging folder.
