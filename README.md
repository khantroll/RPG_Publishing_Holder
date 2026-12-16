# RPG Publishing Holder

Continuity repository for the agent-assisted tabletop RPG publishing toolkit. Project-scoped snapshot of the desktop publishing and RPG work in agent-skill-catalog at commit `108961c5b68353961c042b6804444efce6c62e2c`, plus a development handoff. Not a new release or a claim of production readiness.

**Start here:** [Handoff](docs/HANDOFF.md) · [Roadmap](docs/ROADMAP.md) · [Architecture and visual reference](docs/CARTOGRAPHY-DESIGN.md) · [Black Pyramid evaluations](docs/BLACK-PYRAMID.md) · [Agent instructions](AGENTS.md).

## Working components
- 19 original portable skills in two packs: desktop-publishing (9) and rpg-publishing (10).
- Source-preserving RPG layout methods, HTML/CSS starter templates, ASCII-to-SVG transcription and reference validation.
- Geometric renderer with polygon/circle floors, explicit wall segments, 17 semantic symbols, clipped grids, six themes and used-symbol legends.
- Synthetic fixture and tests; three historical pilot reports.

## Quick start (Python 3.10+)
```sh
python scripts/package_manager.py validate
python -m unittest discover -s tests -v
python -m unittest discover -s rpg-publishing/tools -v
python -m unittest discover -s rpg-publishing/geometry -v
python rpg-publishing/geometry/demo.py output/maps
python scripts/package_manager.py install --target codex --project . --pack desktop-publishing --apply
python scripts/package_manager.py install --target codex --project . --pack rpg-publishing --apply
```
Use target claude or generic as appropriate. Omit --apply for dry run. The manager exposes only the two relevant packs; installation copies instructions, not optional tooling. Original catalog remains unchanged and is not automatically synchronized. [Snapshot scope](snapshot/source.json).

## Privacy and status
This repository is public. Original code and skills retain MIT notices. Third-party module, reference images, private PDFs and reconstruction data are not republished. See the private benchmark inventory. Geometry/theme preview is implemented, but independent source reconciliation, player maps, scale, VTT adapters, automatic module parsing, illustrated themes and native runtime trials remain unfinished. Upstream test evidence is historical; no fresh local test run in this holder yet.
