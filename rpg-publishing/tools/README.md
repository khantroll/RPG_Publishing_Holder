# Optional local tools

Benchmark-consolidation helpers (`pdf_review.py`, `source_fidelity.py`, `rebuild_check.py`, `handout_review.py`, `procedural_illustration.py` and `run_metadata.py`) are generic and source-independent. They do not parse Black Pyramid, Crypts or Stilldorf data.
Python 3.10+, standard library. Run from repository root:
```sh
python rpg-publishing/tools/rpg.py import-ascii map.txt map.json --id floor-1
python rpg-publishing/tools/rpg.py render-map map.json map.svg --style classic
python rpg-publishing/tools/rpg.py validate-adventure adventure.json issues.json
python rpg-publishing/tools/rpg.py export-scene reviewed.json scene.json
python -m unittest discover -s rpg-publishing/tools -v
```
SVG is a referee-only glyph transcription: adjacent wall symbols are connected visually, doors retain their original character, labels retain exact coordinates. It is not a surveyed floor plan, player-safe map or tactical grid. No geometry is automatically exported. The scene command writes a neutral JSON format only, requires an explicit approval/evidence record and positive dimensions, and checks segment bounds; it cannot authenticate human approval or inspect actual player image contents. Target-specific import and fog/visibility are not implemented. Adventure validation checks ID reconciliation and dependency endpoints, not route reachability. Schemas describe the initial interchange format, not full rules models. CSS templates are starting styles, not a full automatic module parser or renderer. Review all inputs and outputs; no remote calls, font downloads or automatic installs.

## Player map review
`handout_review.py` checks each referee-only location you list on two maps rendered at the same size. It needs Pillow.
```sh
python rpg-publishing/tools/handout_review.py player.png referee.png locations.json --sheet review.png
```
`locations.json` is a list such as `[{"name": "Cave", "box": [130, 938, 192, 993], "verdict": "pass", "reason": ""}]`. Boxes are left, top, right, bottom in pixels, drawn tightly around the referee symbol and marker. Run it once without verdicts, inspect the side-by-side sheet, then add them. The command fails until every location has a `pass` verdict, with a reason wherever a flag was raised.

Flags are `copied artwork`, `gap` and `unusual color`. They prompt a review and can miss a leak, so an unflagged location still needs a look.
