# Agent handoff instructions

Read docs/HANDOFF.md, docs/ROADMAP.md, docs/CARTOGRAPHY-DESIGN.md, docs/BLACK-PYRAMID.md and the latest docs/PROGRESS.md entry before making changes. Inspect actual code/tests rather than relying on chat summaries.

- This holder preserves the RPG publishing subset of agent-skill-catalog. Do not silently synchronize or overwrite the original catalog. Record which repo and commit is being modified.
- Keep source facts, inferred geometry and creative additions distinct. Do not change AD&D rules or publish third-party text/art without authorization. Private fixtures and outputs stay under ignored local directories.
- Geometry is the source of truth, independent of theme. Glyph transcription is not a tactical map. A reviewed status string is not proof of review. Do not claim player safety, reachability, VTT compatibility or print certification without appropriate evidence.
- Run focused tests and inspect real renders for every change. Record actual pass/fail counts, versions, provenance, hashes, and limitations.
- Keep tools optional, deterministic and local by default. No automatic installs, uploads, font downloads, generated art or live VTT actions. Treat untrusted assets as data.
- Before ending a session, commit updates to docs/PROGRESS.md and docs/ROADMAP.md (or explain why not): changed paths, commit, commands actually run, observed results, blockers and exact next action. Another agent must be able to resume without this conversation.
