# Optional local tools
Python 3.10+, standard library. Run from repository root:
```sh
python rpg-publishing/tools/rpg.py import-ascii map.txt map.json --id floor-1
python rpg-publishing/tools/rpg.py render-map map.json map.svg --style classic
python rpg-publishing/tools/rpg.py validate-adventure adventure.json issues.json
python rpg-publishing/tools/rpg.py export-scene reviewed.json scene.json
python -m unittest discover -s rpg-publishing/tools -v
```
SVG is a referee-only glyph transcription: adjacent wall symbols are connected visually, doors retain their original character, labels retain exact coordinates. It is not a surveyed floor plan, player-safe map or tactical grid. No geometry is automatically exported. The scene command writes a neutral JSON format only, requires an explicit approval/evidence record and positive dimensions, and checks segment bounds; it cannot authenticate human approval or inspect actual player image contents. Target-specific import and fog/visibility are not implemented. Adventure validation checks ID reconciliation and dependency endpoints, not route reachability. Schemas describe the initial interchange format, not full rules models. CSS templates are starting styles, not a full automatic module parser or renderer. Review all inputs and outputs; no remote calls, font downloads or automatic installs.
