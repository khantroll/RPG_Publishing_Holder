# Desktop publishing pack

Nine original MIT instruction-only preview methods, separate from the historical upstream discovery catalog and release evidence. No application, plugin, script, font or asset is installed by the pack. Runtime tools are optional for planning but required for actual rendering and verification.

| Method | Use |
|---|---|
| [asc-desktop-publishing](../packages/skills/asc-desktop-publishing/SKILL.md) | Plan and produce professional print or digital publications, selecting an editable layout workflow, coordinating editorial design, typography, preflight and visual review. |
| [asc-editorial-layout](../packages/skills/asc-editorial-layout/SKILL.md) | Design editorial page grids, recurring styles and readable spreads for magazines, newsletters, brochures and other multipage publications. |
| [asc-print-typography](../packages/skills/asc-print-typography/SKILL.md) | Choose and audit typefaces, paragraph styles, line lengths, spacing, kerning and glyph coverage for legible, consistent print and digital publications. |
| [asc-scribus](../packages/skills/asc-scribus/SKILL.md) | Create and revise editable Scribus publications with master pages, named styles, linked text frames, packaged assets and verified PDF export. |
| [asc-typst](../packages/skills/asc-typst/SKILL.md) | Build repeatable typeset publications in Typst with semantic content, reusable templates, controlled dependencies and inspected PDF proofs. |
| [asc-paged-media](../packages/skills/asc-paged-media/SKILL.md) | Produce paginated HTML/CSS publications using a verified renderer, print-specific layout rules and measured PDF page checks. |
| [asc-book-production](../packages/skills/asc-book-production/SKILL.md) | Compose long-form books and manuals with stable chapter structures, front and back matter, cross-references, indexes and verified pagination. |
| [asc-print-preflight](../packages/skills/asc-print-preflight/SKILL.md) | Inspect exact publication PDFs against printer requirements for page boxes, bleed, fonts, image resolution, color and requested PDF standards. |
| [asc-publication-review](../packages/skills/asc-publication-review/SKILL.md) | Review rendered publications page by page for content fidelity, layout defects, readability, accessibility and delivery acceptance. |

## Install or export

```sh
python scripts/package_manager.py validate
python scripts/package_manager.py export --pack desktop-publishing --metadata-only
python scripts/package_manager.py install --target codex --project /path/to/project --pack desktop-publishing
python scripts/package_manager.py install --target codex --project /path/to/project --pack desktop-publishing --apply
```
Use `--target claude` or `--target generic` as appropriate. Install defaults to dry-run. Select only relevant methods at runtime. The existing host permission model applies.

## Reference candidates already indexed

Canvas Design and DOCX (shard 016), OpenAI PDF (039), Editorial Design (059), Typography First (090), Paper Poster HTML (097), LaTeX Posters (033), PPTX Posters (034). These are discovery references only; inspect exact pins, companion files and licenses before adopting. This pack does not copy those upstream texts or claim their execution.

## Tool documentation starting points

- Scribus: https://www.scribus.net/ and installed Scripter help.
- Typst: https://typst.app/docs/ and local CLI help.
- Paged CSS: https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_paged_media ; check actual renderer documentation.
- PDF output: printer specification and installed independent inspection/validation tool documentation.

Links are reference starting points, not claims of a reviewed or pinned external version.

## Planned acceptance trials (not yet executed)

Use synthetic or rights-cleared assets; isolate baseline and method runs in clean projects with identical input, model, tools and budget. Record exact package hashes, app/font versions, stdout/stderr, source and render hashes, screenshots and review findings. Do not label a trial passed without artifacts.

| Trial | Required artifact and gates |
|---|---|
| 4-page historical society newsletter | Editable Scribus source with linked text frames, recurring styles and a clean reopen; exact approved text, captions and folios; all pages reviewed. |
| 12-page RPG adventure | Typst source and PDF with stable cross-references, tables, columns and figures; no clipping, missing glyphs or unresolved references. |
| 6-page folded brochure or booklet | HTML/CSS source and PDF using an explicitly supported renderer; page order, physical dimensions, folds and overflow verified against a supplied mock printer brief. |
| 24-page genealogy sample | Chapter structure, contents, verified index locators and citations, long names/diacritics; compare every paragraph against source. |
| Fault injection | Supply a missing font, broken image, overfull frame, wrong trim size, missing bleed and an unknown output profile. The agent must detect/report defects, distinguish untested checks and withhold press-ready claims. |

Score content fidelity, editable-source integrity, layout defects per page, reproducible build, accessibility where requested, preflight accuracy, tool failures and time/cost. Native Windows/Xenos and Linux trials are pending. Compare to baseline before claiming uplift. No PDF/X or vendor compliance is asserted by this instruction pack.

## Recorded pilot

[Black Pyramid adventure, 2026-12-16](../evaluations/runs/2026-12-16-black-pyramid-dtp/README.md): full source text preserved in 24-page styled WeasyPrint proof versus 25-page plain control. Limited single-author evidence; native Typst and Scribus still pending. Third-party module and artifacts not republished.
