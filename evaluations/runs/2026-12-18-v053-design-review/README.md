# v0.5.3 publication design and acceptance

Status: six-page design sample awaiting owner approval. The complete adventure was not rebuilt. All v0.5.2 and earlier artifacts are unchanged.

## Rendering defects in v0.5.2

| Defect | Cause | Correction |
|---|---|---|
| Canonical maps blank on pages 28, 30, 32 and 34 of all three editions | The renderer put a `<g>` inside `<clipPath>`, which SVG forbids. Browsers then clip away the floor and grid. CairoSVG tolerates it, so PNG checks passed. | Clip shapes are now direct children of `clipPath`. Maps stay vector in the PDF. |
| All three bookmarks pointed to the wrong page (1, 2, 37; headings are on 3, 27, 36) | Destinations were guessed from text that also appears in the contents list | Destinations come from the display heading itself, and a mismatch stops the build |
| Printing could hang or time out | Headless Chrome lingers after writing the PDF | The tool waits for a complete PDF, then stops Chrome |

Map check: each printed map is compared with its CairoSVG rendering in 256 equal tiles; the worst tile must stay under 36. The twelve v0.5.2 maps score 46.6 to 208. The same maps printed after the fix score 8.2 to 27.1.

SVG files rendered before this fix still contain the invalid clip path and must be rendered again before the next full build. The check stops the build if they are not.

## Design rationale

- Identity: the blue of classic module maps, black stone and desert sand. Bookman Old Style for display, Palatino Linotype for text, Franklin Gothic Demi Condensed for labels. All fonts are embedded.
- Cover: original vector art drawn to the manuscript's proportions (150 m tall, 75 m wide at the top), with the entrance near the point, whirling sand and a party for scale. The two runes are invented, because the source describes their meaning but not their shape.
- Encounters: numbered blue squares match the map. The puzzle appears as a blackboard, the new magic item as a tinted panel, and dice and saving throws are bold.
- Map: one printed cell per manuscript glyph, so doors sit inside walls, room 8 is closed and room 1 shows its opening.
- Statistics: both cloakers share one table because their fields are identical. Armor Type, descending AC and THAC0 are unconverted.
- Handout: Knoedag's letter, which the manuscript says Aldari shows the party. No page number, room key or referee text.
- Quick reference: labelled as an addition. Teleport pairs are drawn on a section of the inverted pyramid.

## Skills applied

`asc-editorial-layout` (grid, recurring styles, dense page first), `asc-print-typography` (roles, embedded fonts, even letter spacing), `asc-rpg-module-layout` (labelled additions, map-to-room lookup), `asc-rpg-statblocks` (field-by-field comparison, no conversion), `asc-rpg-handouts` (verbatim text, secrecy check), `asc-rpg-art-direction` (original art, invented details declared), `asc-dungeon-cartography` (glyph-exact redraw, unexplained letters reported), `asc-publication-review` and `asc-print-preflight` (checks on the exported PDF, all pages inspected).

## Verification on the exported PDF

- Verbatim passages on pages 1, 2, 4 and 5 and the editorial rows on page 6: 44 of 44 found exactly once, in order. Normalized: quote shape, whitespace, `)` after room numbers, list dashes and stat colons.
- Floor 1: all 345 cells match the manuscript for wall or floor, label, door position and door type, with no stray doors.
- Six bookmarks reach their headings; text stays in the safe area; only the planned fonts are embedded.
- Quick reference: every number occurs in its cited manuscript lines. That check cannot prove meaning, so an independent reviewer compared the relations by hand.

An independent agent review found the checker gaps, slow Chrome exit and quick-reference omissions that were then corrected. The corrections themselves were tested and visually inspected but not independently reviewed again.

## Open points

- Canonical `floor-1.json` omits the region for room 1, so its "1" prints blue on blue. It also leaves several doors beside their walls. The sample map avoids this by using the manuscript grid; the geometry data needs its own fix before the full rebuild.
- The manuscript's map scale conflicts with its stated floor size, so the plate gives no scale.
- Bleed, ICC, PDF/X and accessibility tags are unverified; no printer specification exists.
- Laying out at 4x and scaling down corrects Chrome's letter spacing. Only the sample uses it so far.
