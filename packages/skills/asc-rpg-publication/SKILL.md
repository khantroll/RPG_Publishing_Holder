---
name: asc-rpg-publication
description: "Coordinate a source-faithful tabletop RPG publication with separate referee and player artifacts, map validation, ruleset-aware layout and release review."
---

# RPG publication
1. Record source edition, license, attribution, original hashes, intended audience and deliverables. Preserve the entire source where required; distinguish original text, formatting, editorial additions and proposed rules changes. Never convert rules by default.
2. Build an encounter index with scoped stable IDs, source spans, room references, clue/lock dependencies and original stat fields. Use asc-adventure-validation and asc-rpg-statblocks.
3. Build canonical map records with source coordinates; use asc-dungeon-cartography or asc-world-cartography. Do not treat inferred geometry as confirmed; retain original maps.
4. Establish typography, page styles and renderer with desktop-publishing methods. Produce a representative encounter, map and handout before scaling. Use asc-rpg-module-layout, asc-rpg-handouts and asc-rpg-art-direction.
5. Generate referee edition, editable source, and separate player assets. Use asc-vtt-export only for reviewed geometry. Inspect text fidelity, page navigation, map labels, spoilers, rules and render quality; record all failures and unresolved issues.
6. Publish only to authorized destinations and only under the source rights; do not upload third-party fixtures by default. Report proof vs validated release, tool versions and checks actually run. The optional support engine is in rpg-publishing/; skills remain inert until the host chooses to run tools.

## Benchmark-derived release gates
7. Before scaling a publication, record character-position and sentence-level fidelity reports, including explained differences and ordering changes. A token count alone is insufficient.
8. Run the build twice from clean directories and compare output hashes. Record the start time before source analysis, model/reasoning/resource settings when available, and every revision cycle.
9. Preserve the complete source in a printed appendix and, where rights permit, as an exact embedded attachment. Verify both forms against the original bytes/text.
10. Validate ligature-free searchable text, bookmark destinations, hyperlinks and embedded attachments on the closed PDF. Any anonymized copy must preserve those structures while removing only workflow metadata.
