# v0.4.1 Visual Refinement Evaluation

This follow-up milestone addresses the cloud visual review without changing canonical geometry.

## Corrections

- Floor clipping retains normalized outer/inner winding, so holes subtract correctly and overlapping regions render as one continuous floor.
- Explicit walls remain the only architectural boundary strokes; theme polygon outlines are disabled to remove unintended seams.
- Door graphics align their width with the wall opening and use graphical type/state legend entries.
- Scale bars convert physical units through `units_per_grid`; north arrows render only when orientation evidence is present.
- Monochrome exterior hatching is localized and bidirectional. Parchment, classic-blue and technical treatments use distinct line/grid/texture settings.
- Legend spacing and title hierarchy were tightened for letter/A4 proofs.

## Evidence

Private artifacts are under `D:\AgentDevelopment\Projects\RPG_Publishing_Holder\artifacts\milestones\v04-style-engine`. They include full-resolution individual PNGs/SVGs, 2x comparison sheets and letter/A4 PDF proofs for synthetic and Black Pyramid Floor 1 maps. The manifest records SHA-256 values.

Validation from the repository root:

```powershell
$py='.\.venv-rc\Scripts\python.exe'
& $py rpg-publishing/geometry/test_cartography.py  # 35 tests, OK
& $py rpg-publishing/tools/test_rpg.py             # 5 tests, OK
& $py -m unittest discover -s tests                # 9 tests, OK
git diff --check                                   # clean
```

The geometry suite includes deterministic pixel comparisons of repeated CairoSVG rasterizations for all four publication styles and regression coverage ensuring typed secret doors do not become traversable adjacency. Synthetic and Floor 1 comparison sheets were inspected after regeneration. Floor 1 remains an inferred, referee-only reconstruction; unresolved source details and physical adjacency limitations remain unchanged.
