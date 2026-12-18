# v0.5 Black Pyramid source collection

The verified private publishing ZIP supplied source-grid JSON/SVG traces for Pyramid Floors 1–4 and the complete original manuscript. This milestone adds deterministic tooling to preserve those sources, produce four-style map outputs, and build three private text editions without committing third-party source text or generated publications.

## Evidence and limitations

- Source manuscript SHA-256: `a1c422ab23af901f69ff6e60b87fa13299f8c568c85b3042b13130ba02f26fd9`.
- Source-grid traces are retained as the strongest map evidence.
- Canonical floor JSON is polygonized from the recovered pilot SVG wall networks and retains explicit traced walls. Room semantics, physical scale, navigation, physical adjacency and player-map safety remain unresolved where source evidence is insufficient.
- The private source-fidelity report lists unresolved room, door, glyph, scale and topology questions, including Floor 1 and inter-floor links.

## Validation

Repository-local `.venv-rc`: geometry/collection tests 37/37, RPG tool tests 5/5, package tests 9/9, four floor canonical maps validated, compilation and `git diff --check` passed. Private edition PDFs were text-extracted with PyMuPDF and inspected at print-size page dimensions.

Private outputs are under `D:\AgentDevelopment\Projects\RPG_Publishing_Holder\artifacts\milestones\v05-complete-black-pyramid` and are recorded in its manifest. Three PDFs preserve the complete source text and author attribution, with additions marked as editorial or reconstructed.
