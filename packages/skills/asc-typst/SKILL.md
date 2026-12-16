---
name: asc-typst
description: "Build repeatable typeset publications in Typst with semantic content, reusable templates, controlled dependencies and inspected PDF proofs."
---

# Typst typesetting
- Detect the local Typst CLI/version and installed fonts. Use version-matched official documentation for syntax and PDF-standard support. Avoid unapproved package downloads; pin approved package versions and retain dependency provenance.
- Separate content, style/template and assets. Establish page dimensions, margins, numbering, columns, headers/footers, semantic heading styles, figure/caption rules, table formatting and bibliography. Keep page break decisions in the template or explicit structure rather than scattered hacks.
- Use stable labels and cross-references; generate outline and bibliography from structured content. Keep source citations and author-supplied data intact. Check long titles, multi-page tables, figures, notes, non-Latin scripts and overflowing/unbreakable content.
- Work in a bounded project root; resolve paths to approved local assets. Do not allow document code to fetch secrets or arbitrary host files. Compile with a command such as `typst compile main.typ proof.pdf` after confirming installed help; retain stderr and exit status. Record font availability and version.
- Recompile after editing, check references and extracted text, render all pages, compare page count and sequence, correct overflow and verify final output. For print production verify actual PDF boxes, color, font embedding and requested standard; do not equate a successful compile with print readiness.
## Output
.typ sources, templates, approved asset inventory, exact build command/version, PDF, inspection report and unresolved dependencies. If no compiler exists, identify source as uncompiled; never imply it rendered.
