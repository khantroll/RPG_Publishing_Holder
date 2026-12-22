# Progress log

## 2026-12-16 — continuity snapshot
- User requested dedicated holder after loss of conversational context.
- Copied agent-skill-catalog state at `108961c5b68353961c042b6804444efce6c62e2c`: actual geometry/theme implementation, both skill packs, tools, schemas, templates and three pilot reports.
- Adapted manifest, manager and package tests to 19 relevant skills. Original source/skill files retained; no source repo changes.
- Added project handoff, architecture and visual reference, private fixture inventory, roadmap and agent rules.
- Public holder intentionally omits third-party module, reference images, private PDFs and private geometry draft.
- No new renderer work or fresh local tests in transfer. Prior test reports are historical evidence.
- Next action: run package/tool/geometry tests and demo, inspect outputs, then Phase 1 geometry correctness. Record results here.

## 2026-12-17 — Citadelraven infrastructure pilot
- User confirmed Forgejo/Tailscale installed on YunoHost, 25–30 GB free; Nextcloud reinstall possible, T1700 no longer available.
- Prepared read-only audit and opt-in private pull mirror/WebDAV verification script and deployment runbook. GitHub remains authoritative; no bulk migration, public exposure or private artifact upload.
- No direct server connector available; no remote installation, configuration or live API tests performed. Next action: user runs audit locally, reviews actual storage paths/old data, creates pilot mirror and Nextcloud workspace using runbook. Record verification and backup/restore before expansion.

## 2026-12-17 — post-audit deployment decision
- User supplied local audit; resource-constrained profile selected for initial deployment. Defer Nextcloud, use existing Syncthing for one-writer artifact replication if available; verify networking rather than assume tailnet. Keep exact host inventory private.
- Prioritize private Forgejo pilot via UI, independent backup and restore, synthetic file sync proof and resource monitoring. No server changes or live tests performed by assistant. See resource-constrained deployment option in infrastructure/citadelraven/README.md.

## 2026-12-17 — pilot mirror migration
- User reports RPG Publishing migration to Forgejo complete. No direct connection to Forgejo in this session; mirror privacy, pull mode, branch/ref parity and test clone remain to be independently verified.
- Next: manually sync the mirror, compare main and other refs against GitHub, test clone; configure a private Syncthing artifact folder (workstation send-only, server receive-only), verify synthetic file readback and SHA-256, monitor disk and RAM. Preserve an independent backup before bulk migration or real private artifact replication.

## 2026-12-17 — cloud-agent access decision
- Local agent reports private Forgejo pull mirror/main parity and XENOS-side Syncthing setup; server-side sync proof still awaiting result. Keep original MacBook shares untouched.
- Added cloud-access decision record and explicit local artifact authority/verification gates. Direct custom MCP plan eligibility must be confirmed; secure outbound tunnel documented but not deployed. Existing GitHub plus local agents is the immediate path, optional cloud exchange only with approval. No new server apps, ports, uploads or live configuration changes.

## 2026-12-17 — artifact sync configured and verified
- Configured Syncthing: workstation send-only, server receive-only with simple versioning (keep 2) and a 10 GiB free-space floor. Synthetic file SHA-256 matched; versioned copy confirmed after deletion. Forgejo pull mirror is private and `main` matched GitHub at `a548d01`.
- Changed paths: infrastructure/citadelraven/README.md (section 6), docs/PROGRESS.md, docs/ROADMAP.md. No code changed; package/tool/geometry tests not run.
- Next: independent backup of the Forgejo mirror with a test restore, then restore private fixtures into the artifact folder and verify hashes.

## 2026-12-17 — backup, test restore, fixture search
- Created a YunoHost backup of Forgejo and copied it to a workstation drive, outside the synced folder; SHA-256 matched on both ends. The archive contains application secrets: keep it private.
- Test restore from the workstation copy: `git fsck --full` passed, a clone gave `a548d01` with 93 files, and the database dump ends with the PostgreSQL completion marker. The database was not loaded and the application was not reinstalled.
- The mirror was behind GitHub by the documentation commits made today (scheduled refresh).
- Private Black Pyramid fixtures: no matching filenames found in workstation user folders, Google Drive or the server; the search of two large drives was incomplete. Nothing restored.
- Commit 07eabf0 accidentally contained merge-conflict markers in this file; fixed in the following commit. No code changed; tests not run.
- Next: user supplies the original files (see BLACK-PYRAMID.md inventory); verify the source SHA-256, then add a private manifest under the artifact folder's evaluations/.


## 2026-12-17 — artifact recovery and replica verification
- Sync re-test: synthetic file SHA-256 matched on workstation and server; folder complete, no errors. Server: about 850 MiB RAM available, load 0.05, no swap activity, 23 GiB disk free. Workstation CPU was at 100% from unrelated work.
- Recovered the original black_pyramid.txt (62,470 bytes; SHA-256 matches BLACK-PYRAMID.md), its readme, one differing ASCII variant archive and copies of the three evaluation reports. A private manifest and missing-item inventory are under evaluations/ in the artifact folder.
- Still missing: the eight listed pilot PDFs/ZIPs/test report, both blue-map reference images, the Floor 1 draft, SVG maps and theme renders. The MacBook and earlier cloud-chat downloads were not searched.
- 8 artifact files: replica verified by SHA-256 on the server (8/8 OK); an independent copy on a second workstation drive also matched.
- Changed paths: docs/PROGRESS.md, docs/ROADMAP.md. No code changed; tests not run. Private files are not in Git.
- Next: user checks the MacBook and earlier chat downloads for missing items; then ROADMAP Phase 0 test re-run and Phase 1.

## 2026-12-17 — publication artifacts and references recovered
- A recovery package from the original cloud conversation was imported into the private artifact folder. All 46 files in its manifest matched by size and SHA-256; no existing file was overwritten.
- Recovered: pilot PDFs, both publishing pilot ZIP packages, test report, HTML layouts, page renders and two blue-map reference images. The ZIPs hold 36 entries, including 8 SVG maps and 4 map JSON files. Standalone PDFs and archived copies may be different builds; both are kept.
- Still missing: the later geometric Floor 1 draft and rendered six-theme outputs.
- Replica: 59 of 59 files matched by SHA-256 on the server (one needed a manual rescan to be picked up). A new independent copy on a second workstation drive matched. Private manifest, inventory and ZIP content list updated; earlier versions kept.
- Changed paths: docs/PROGRESS.md, docs/ROADMAP.md. No code changed; recovered scripts not run; tests not run. Private files are not in Git.
- Next: ROADMAP Phase 0 test re-run, then Phase 1 geometry correctness.

## 2026-12-17 — v0.3 geometry milestone draft
- Baseline in holder: Python 3.14.2; geometry tests 8/8, RPG tool tests 5/5, package tests 8/9 with the Windows symlink test blocked by WinError 1314. Synthetic demo reproduced hash `53b7aa293b7c24770fba1a2e6231dd90f814cb87b9059b1ac9ed21f1c98162b1`.
- Changed paths: `rpg-publishing/geometry/cartography.py`, `rpg-publishing/geometry/test_cartography.py`, `rpg-publishing/geometry/render_png.py`, `rpg-publishing/schemas/geometric-map.schema.json`, `rpg-publishing/geometry/README.md`, `docs/ROADMAP.md`.
- Added private artifact `artifacts/milestones/floor-1/black-pyramid-floor-1.json`, three SVGs, three PNGs and a side-by-side preview. Draft geometry hash: `42af94a1908726db28b1fa78217583619f4a25f06d6d8fd90f8d777f032555fd`.
- The Floor 1 map is explicitly inferred/referee-only. Room extents and door orientations are unresolved; no physical scale or player/VTT safety is claimed. PNGs were rendered with local Pillow 12.3.0; SVGs use the deterministic renderer.
- Checks run: geometry 14/14 after review fixes, private Floor 1 validation pass, SVG generation pass, PNG generation pass and visual inspection of classic-blue/parchment/side-by-side output. Independent review completed; findings on schema predicates and topology remain documented limitations. Source commit: the final commit on `main` for this entry (see `git log --oneline`).

## 2026-12-17 — v0.3 Alpha cloud review
- Static review of a798b04 recorded in evaluations/runs/2026-12-17-v03-alpha-review/README.md. Floor holes, real door openings, topology, raster parity and schema/runtime consistency remain blockers. Private renders not inspected and tests not independently rerun in cloud session.
- Next: v0.3 Beta geometry correctness gates in review; use synthetic fixtures then re-review private Floor 1. No infrastructure changes.

## 2026-12-17 — v0.3 Beta geometry gates
- Addressed Alpha P0/P1 findings in `cartography.py`, `render_png.py`, `boolean.py`, the JSON schema and geometry tests. SVG now renders overlapping regions through a union mask and subtracts contained holes; explicit walls support stable IDs and door openings use wall ID, offset, width and normal orientation. Explicit traversable connections are separated from clue edges and exposed through `adjacency()`.
- Added optional Shapely exact-union adapter. Shapely is not installed in this environment, so no dependency was added; absence is explicit and SVG mask rendering remains deterministic.
- PNG generation now creates canonical SVG first, using CairoSVG when available and a documented Pillow fallback otherwise. Schema/runtime parity and deep-copy theme invariance are tested.
- Synthetic geometry tests: 22/22 passed. Private Floor 1 draft validates and was regenerated into `D:\AgentDevelopment\Projects\RPG_Publishing_Holder\artifacts\milestones\v03-beta` without modifying the prior milestone. Visual side-by-side inspection completed locally.
- Remaining limitations: Floor 1 source ambiguity remains; CairoSVG and Shapely were unavailable; package symlink security test still requires Windows symlink privilege. Next action: independent Beta review, then commit/push only code, tests, docs and non-sensitive evaluation evidence.

## 2026-12-17 — v0.3 Release Candidate
- Added `requirements-rc.txt` and repository-local `.venv-rc` with Python 3.14.2, Shapely 2.2.0, CairoSVG 2.9.1, Pillow 12.3.0 and jsonschema 4.26.0; system Python was not changed.
- Replaced backend-sensitive SVG masks with nonzero-winding clip paths for union/hole rendering. Added Shapely-backed exact union validation, door type/state/width rendering, independent wall openings, physical adjacency checks, and boundary/overlap negative tests.
- Updated the package symlink-escape test to use a Windows junction fallback when symlink privilege is unavailable; security coverage now passes without skipping.
- RC validation: geometry 27/27, RPG tools 5/5, package tests 9/9. Private Floor 1 regenerated under `D:\AgentDevelopment\Projects\RPG_Publishing_Holder\artifacts\milestones\v03-rc` using CairoSVG, with side-by-side comparison, validation report, source uncertainty report and manifest.
- Next action: independent RC review and final release decision. Do not begin Floors 2–4, player maps or VTT exports.

## 2026-12-17 — v0.4 cartographic style engine
- Started from RC commit `3eb3bf9`. Expanded themes into configurable publication systems with four accepted styles: classic-blue, monochrome, parchment and technical. Added symbol variants, theme-specific line weights/textures/typography, generated legends, borders, titles and metadata-gated north/scale indicators.
- Normalized polygon winding, retained nonzero-winding union/hole rendering, corrected door alignment/state styling, and kept wall openings independent from doors. Production PNGs now rasterize the canonical SVG through CairoSVG; no simplified fallback is used.
- Added synthetic rights-cleared regression coverage for rectangular/circular/diagonal geometry, doors, secret doors, stairs, pillars, pools and other environmental symbols. Geometry/theme invariance and SVG-to-PNG dimensions pass.
- Focused geometry suite: 30/30. Full package/tool suites and `git diff --check` are recorded in the v0.4 evaluation report. Supported environment remains repository-local `.venv-rc` with Python 3.14.2, Shapely 2.2.0, CairoSVG 2.9.1, Pillow 12.3.0 and jsonschema 4.26.0; system Python was not changed.
- Private milestone artifacts are under `D:\AgentDevelopment\Projects\RPG_Publishing_Holder\artifacts\milestones\v04-style-engine`, preserving prior milestones. Synthetic geometry hash: `42b64d103d8458d97f21e760868c82eae9f4f21de025f751af9d0e2fb148cf68`; Floor 1 draft hash: `42af94a1908726db28b1fa78217583619f4a25f06d6d8fd90f8d777f032555fd`.
- Visual review found all four styles render the same Floor 1 geometry; source uncertainty and physical/navigation adjacency limitations remain documented. No additional floors, player maps or VTT exports were started.
- Follow-up review corrections: holes now retain subtractive winding, door symbols align along wall openings, scale bars convert physical units through `units_per_grid`, north arrows require explicit orientation evidence, and old-school hatching uses two directions. Focused geometry coverage is now 33/33; private v0.4 renders and manifest were regenerated from the follow-up source.

## 2026-12-17 — v0.4.1 visual refinement
- Removed theme polygon-outline seams so explicit architectural walls remain consistent, tightened grid and wall weights, improved title/legend composition, and added graphical door legend entries.
- Added deterministic CairoSVG pixel-regression coverage for all four styles and a proof renderer producing letter/A4 PDFs. Regenerated full-resolution individual maps, comparison sheets and print proofs for synthetic and private Floor 1 artifacts.
- Validation: geometry 35/35, RPG tools 5/5, package tests 9/9, diff check clean. Typed secret-door adjacency is explicitly covered. Evaluation: `evaluations/runs/2026-12-17-v041-visual-refinement/README.md`. No remaining Black Pyramid floors, player maps or VTT exports were started.

## 2026-12-17 — v0.5 Black Pyramid source collection
- Started from `08276b5`. Recovered and verified the original manuscript and pilot source-grid JSON/SVG maps for Pyramid Floors 1–4 from the private publishing ZIP. Built a private collection with all four styles, high-resolution PNGs, editable SVGs, comparison sheets, four inn maps and three complete source-text edition PDFs.
- Added reusable `black_pyramid_collection.py` and `publish_black_pyramid.py` tooling. Source text and source-grid traces remain private; only code/tests/non-sensitive documentation are committed.
- Canonical polygon maps for Floors 2–4 and inns are explicitly inferred review placeholders around confirmed keyed labels and glyph locations. They are not certified architectural reconstructions. Floor 1 ambiguities, physical scale, wall attachment and inter-floor topology remain documented in the private source-fidelity report.
- Validation: geometry/collection tests 36/36, RPG tools 5/5, package tests 9/9, all 8 private canonical maps validated, Python compilation and diff check passed. Private milestone: `D:\AgentDevelopment\Projects\RPG_Publishing_Holder\artifacts\milestones\v05-complete-black-pyramid`.

## 2026-12-17 — v0.5.1 integration correction
- Replaced the v0.5 rectangular review placeholders in the floor collection with polygonized wall networks traced from the recovered pilot SVGs; source-grid JSON/SVG remains preserved as evidence appendices.
- Canonical floor SVG/PNG output now uses the traced geometry engine. Door glyphs attach only when their width interval lies within a wall segment; otherwise they remain explicitly unresolved.
- Replaced Pillow publication-page generation with editable HTML/CSS and a searchable PDF pipeline. The isolated environment includes WeasyPrint and PyMuPDF; this Windows host lacks WeasyPrint's native GTK libraries, so the local proof build used Chrome's headless vector PDF backend and PyMuPDF TOCs/text extraction.
- Validation: collection geometry 37/37; four floor maps validate; three private editions are 33-page searchable PDFs with three bookmarks and embedded fonts. Source extraction comparison is recorded in `pdf-validation.json`; source uncertainty and physical/navigation limitations remain documented.
- Follow-up: the repository package manager validated all 19 managed skills and installed the desktop-publishing and RPG-publishing packs into the ignored project-local `.agents/skills/` directory. Their application and deliberate non-claims for stat blocks, handouts and reachability are recorded in the v0.5 evaluation report.

## 2026-12-18 — v0.5.2 skill activation and final publication
- Added an explicit skill activation gate to `AGENTS.md`: validate packages, install the relevant packs, read `SKILL.md` directly when runtime discovery is unavailable, and record concrete application.
- Reworked private edition HTML from a monospaced manuscript dump into structured editorial layout: contents, keyed encounter headings, read-aloud quotation styling, source-derived stat tables, source-supported handout review, integrated canonical/source-grid maps and page navigation. Original source text remains complete and separately hash-verified.
- Added strict PDF fidelity validation: token count, exact ordered sequence and exactly one occurrence; a failed check raises and prevents successful publication build. Added full-resolution representative page previews for each edition.
- Added explicit wall, door and feature glyph traces for inn ASCII maps without inventing closed floor polygons or navigation.
- Validation: geometry 37/37, publication tools 7/7, RPG tools 5/5, package tests 9/9, skill packages 19/19. Private r3 milestone: `D:\AgentDevelopment\Projects\RPG_Publishing_Holder\artifacts\milestones\v052-final-publication-r3`. Renderer: Chrome headless vector PDF fallback; WeasyPrint remains declared but native GTK libraries are unavailable on this Windows host. Vendor PDF/X, ICC, bleed and press checks remain unverified because no printer contract was supplied.

## 2026-12-18 — v0.5.3 design sample and rendering fix
- Found that v0.5.2 maps were blank in all three editions because of an invalid `<g>` inside `clipPath`; fixed in `cartography.py`. Corrected all bookmark destinations and the Chrome shutdown hang. Final-PDF map and bookmark checks now stop a bad build.
- Added `design_sample.py` and `design_sample.css`: six pages, 300 dpi PNGs, one PDF and a verification report. Private output: `artifacts/milestones/v053-design-review/sample`. Evaluation: `evaluations/runs/2026-12-18-v053-design-review/README.md`.
- Validation: geometry 38/38, publication and RPG tools 15/15, package tests 9/9, skill packages 19/19. The full adventure was not rebuilt.
- Next: owner approves or changes the six designs. Then fix room 1 and door placement in the canonical Floor 1 data, render all maps again and apply the design to the full adventure. No v0.6 or VTT work.

## 2026-12-18 — v0.5.4 complete publication

Implementation 9e12e37 on PR #1 head 8ed9488. See evaluations/runs/2026-12-18-v054-complete/README.md for commands, skills, hashes, design decisions and review. The three private 37-page books passed the final checks and visual review. All 67 tests passed. Use artifacts/milestones/v054-complete/Black-Pyramid-v054-private.zip for the verified deliverables. Final folders are classic-blue, monochrome-final, parchment and reconciled. Other folders are intermediate evidence. Owner review of the complete books is next. No VTT work.

## 2026-12-22 — player map spoiler rules
- Branch `player-map-spoiler-rules`, from `v06-benchmark-consolidation` at `d492d3f`. Ported from agent-skill-catalog `48c4b82` (its PR #7).
- Changed `asc-dungeon-cartography`, `asc-world-cartography`, `asc-rpg-handouts`, `packages/manifest.json` and `AGENTS.md`. Player maps must be built from player-approved data, and each secret location needs its own verdict in the QA report.
- Reason: in the model-tier benchmark, the kit-assisted Sonnet player map left a clearing at the troll cave and showed the hill cave mouth, while its QA report said no cave was visible.
- `AGENTS.md` now states that the catalog owns skill text and this repo owns code, tests and benchmark records.
- Known problem, not fixed: `handout_review.py` flags every tile that matches the referee map, so shared trees and roads fail too (2,029 flags on the benchmark village maps).
- Commands: `python3 scripts/package_manager.py validate` (19/19) and `python3 -m unittest discover -s tests` (9/9). Tool and geometry tests were not run because no code changed. No map was rendered.
- `docs/ROADMAP.md` unchanged: no phase or milestone status changed.
- Next: port the v0.6 text in `asc-rpg-handouts`, `asc-publication-review` and `asc-rpg-publication` back to the catalog, so its copies are complete.

## 2026-12-22 — player map review rewrite
- Branch `fix-player-map-review`, from `v06-benchmark-consolidation` at `d2a226b`.
- Replaced the whole-map tile comparison in `rpg-publishing/tools/handout_review.py`. It treated the cream background as artwork and failed all shared terrain. The new review looks only at listed secret locations, flags copied artwork, gaps and unusual colors, writes side-by-side crops, and fails until each location has a verdict.
- `graphical_spoiler_report` and `suspicious_tiles` are removed; only their own test used them. The tile sentence in `asc-rpg-handouts` is gone too, so that file matches agent-skill-catalog `48c4b82`.
- Tried on the two Sonnet village maps from the model-tier benchmark: both troll-cave clearings, the gray Poludius house and the cave mouth were flagged; ordinary house A was not flagged on either map. The bare hill on the no-kit map was also flagged, as expected for a one-off feature.
- Limitation: flags are hints. A loose box around the no-kit troll cave missed the gap; a tight one caught it.
- Tests: tools 36 (1 skipped), geometry 38/38, packages 9/9, skill packages 19/19. Linux, `requirements-rc.txt`.
- `docs/ROADMAP.md` unchanged: no phase or milestone status changed.
- Next: use the review in the next publishing run, starting from a freshly built kit.
