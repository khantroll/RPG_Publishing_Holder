# Cloud-agent access and artifact handoff — decision record

## Current pilot status (2026-12-17)
Local agent reported a private pull mirror with matching GitHub main at the time of its check. XENOS-side Syncthing send-only workspace and device configured. Server-side pairing/folder creation and SHA-256 transfer test proposed and approved for execution by the user in their local workflow; completion evidence not yet available in this chat. Do not infer completion. No host identifiers, credentials or private data are recorded here.

Update (same day): server-side pairing and the SHA-256 transfer test are complete; see README.md section 6.

## Authority and boundaries
GitHub remains code authority; Forgejo is private pull mirror. XENOS is the artifact writer; Citadelraven is a receive-only replica. Do not deposit cloud outputs directly in that replica: receive-only local changes do not propagate to XENOS. Do not change the MacBook's existing folders, add firewall rules, expose ports, install server apps, or switch to bidirectional sync for this pilot. Keep private artifacts outside Git. Sync and file versioning are not independent backups.

## Gate A: finish sync proof
Local agent checks shared device list, folder mode, version retention, 10 GiB free-space floor and path permissions. A tiny synthetic file created on XENOS arrives intact; compare SHA-256 on both devices. Report both hashes, sync status, disk headroom, available RAM and CPU/swap activity after settling. Verify existing MacBook folders unchanged. Do not publish private configuration, host addresses, tokens or device IDs. Report backup status and plan an independent restore test. If any check fails, stop before real artifact imports.

## Gate B: local artifact authority and catalog
After Gate A, restore available original user-owned benchmark materials and prior private outputs to the approved XENOS workspace. Keep originals unchanged; do not reconstruct missing files from memory. Compare hashes against prior reports where available. Create a private manifest under evaluations/ with relative path, SHA-256, bytes, UTC timestamp, source revision, artifact type, visibility and license/redistribution constraints. Record missing items. Verify server replica hashes before claiming persistence. Keep exact private manifest off public Git; commit only non-sensitive counts and evaluation summary. Maintain independent backup before bulk import.

## Gate C: cloud-agent paths
Preferred now: existing GitHub integration for code and handoffs; local Codex/Claude Code for direct reads/writes and rendering on XENOS. For this ChatGPT conversation, transfer a specific approved artifact by attachment and save returned artifacts to XENOS. No server exposure or new cloud provider required. This is not automatic cloud filesystem access.

Optional exchange: use an explicitly authorized, restricted cloud-drive folder as a temporary inbox/outbox, not the canonical store. ChatGPT's existing Google Drive integration may help, subject to actual connector capabilities and permissions. User must approve provider and individual files/categories before copying. Test with synthetic non-sensitive data first, verify upload/readback/download and hashes, no public links or broad sync. Import approved cloud outputs on XENOS; never sync whole private tree to a cloud provider. Do not assume arbitrary binary uploads/downloads work; validate end-to-end. No folder or cloud transfer has been made in this phase.

Future direct access: OpenAI documents Secure MCP Tunnel, an outbound HTTPS connection to a private MCP service without inbound firewall changes. Its ChatGPT custom MCP documentation currently lists Business and Enterprise/Edu access. Confirm account/workspace entitlement and tunnel permissions before implementation; do not assume Plus supports it. API/Codex access is a distinct workflow and may require separate setup/billing. No tunnel deployed. If eligible, place a narrow read-only service on XENOS (not resource-constrained Citadelraven), expose only an explicitly allowlisted project manifest and approved artifact fetch tools, validate size/paths and reject traversal/symlinks, keep secrets outside Git. No shell, arbitrary URL fetch, broad filesystem access, Forgejo admin token or raw Syncthing API. Add write-to-staging only after review, authenticated authorization, size limits, malware checks, collision-safe immutable names and explicit promotion on XENOS. Never let the agent edit the receive-only replica. Test revocation, failure modes and audit logs before enabling real data.

Official references (verified 2026-12-17):
- https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt
- https://developers.openai.com/api/docs/guides/secure-mcp-tunnels
- https://docs.syncthing.net/users/foldertypes.html

## Stop conditions
No new server apps/ports; no private uploads without user approval; no claim that a cloud path works until end-to-end verified. Do not block local RPG geometry/publishing development on cloud-access deployment once local artifacts are safely available. Record actual test evidence, not plans, in the progress log.
