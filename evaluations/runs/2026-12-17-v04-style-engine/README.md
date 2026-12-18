# v0.4 Cartographic Style Engine Evaluation

## Scope

This evaluation starts from RC commit `3eb3bf9` and covers the v0.4 style-engine milestone. It uses a rights-cleared synthetic dungeon for architectural tests and the private inferred Black Pyramid Floor 1 draft for the requested publication comparison. The recovered reference images were inspected from the private workspace; they are not copied into this repository.

## Delivered behavior

- Four configurable styles: classic-blue, monochrome, parchment and technical.
- Canonical SVG is the sole production rendering source; PNG export rasterizes that SVG with CairoSVG.
- Polygon ring winding is normalized before rendering, with nonzero-winding union/hole behavior.
- Explicit architectural walls, independent openings, oriented door intervals and visually distinct door type/state.
- Theme-specific symbols, textures, labels, borders, titles, legends and metadata-gated north/scale indicators.
- Synthetic fixture exercises rooms, circular chamber, diagonal corridor, stairs, pillars, pool, pit, portal, altar, chest, doors and secret door.

## Validation

Repository-local environment: Python 3.14.2; Shapely 2.2.0; CairoSVG 2.9.1; Pillow 12.3.0; jsonschema 4.26.0. The system-wide Python installation was not modified.

The focused geometry suite passed 33/33 after the review corrections. Reproducible validation from the repository root:

```powershell
$py='.\.venv-rc\Scripts\python.exe'
& $py rpg-publishing/geometry/test_cartography.py  # 33 tests, OK
& $py rpg-publishing/tools/test_rpg.py             # 5 tests, OK
& $py -m unittest discover -s tests                # 9 tests, OK
git diff --check                                   # clean
```

Python compilation of `cartography.py`, `render_png.py`, `demo.py` and `test_cartography.py` also passed. The private SVGs and PNGs were regenerated after the follow-up corrections before the manifest was refreshed.

## Private artifacts and visual review

Artifacts are in `D:\AgentDevelopment\Projects\RPG_Publishing_Holder\artifacts\milestones\v04-style-engine` with a SHA-256 manifest and side-by-side 2x PNGs for synthetic and Floor 1 maps. The four style panels visibly preserve room extents, walls, door locations and labels while changing only treatment, typography, symbol variants and legend presentation. Classic blue follows the supplied blue-map cues with solid blue negative space, white floors and clipped grid; monochrome uses hatch; parchment uses warm paper treatment; technical uses a dark schematic treatment.

## Limitations

Black Pyramid Floor 1 remains an inferred, referee-only reconstruction. Its unresolved source details, physical scale and navigation/adjacency limitations are recorded in the private source-uncertainty report. No claim is made that the draft is a player-safe map, complete topology or VTT-ready export. Remaining floors, player maps, VTT export, illustrated terrain and encounter-table page composition are outside this milestone.
