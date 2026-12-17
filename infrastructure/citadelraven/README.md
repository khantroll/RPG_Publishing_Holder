# Citadelraven — RPG Publishing infrastructure pilot

## State and constraints
User reports YunoHost, Forgejo and Tailscale already installed, 25–30 GB free. Nextcloud can be reinstalled. No Dell T1700 available. Use XENOS or other existing workstations for computation; server for Git and artifacts only. No direct server connector found in this session. These files are prepared, not deployed. Server paths, versions, free space on the actual app volumes and URL/authentication settings are unverified.

GitHub remains authoritative (cloud agents can use it); Forgejo is a PRIVATE pull mirror, not a second writable authority. Start with RPG_Publishing_Holder only. Its GitHub source is currently public; no change to GitHub visibility made. Keep all private sources, artwork, PDFs and personal data out of public Git. Do not expose Forgejo, Nextcloud or SSH to the internet for agent access. Do not create shared public links.

## Resource-constrained deployment option (post-audit)
If the host has limited RAM, other active applications or swap use, defer Nextcloud and use an existing Syncthing installation for an initial private artifact replica instead. This supersedes the Nextcloud installation step for that profile. Do not assume Tailscale is present from prior notes: verify installation, then configure separately only if needed. No public port exposure or anonymous sharing. Keep host-specific audit output, app inventory, network identifiers and storage paths local rather than in this public repository.

1. Preserve leftover application data and current app/database backups on an independent destination. Verify recovery; do not remove orphan data merely to free space.
2. Use Forgejo's New Migration UI, Git source, private pull mirror, GitHub pilot URL, no optional metadata/LFS initially; compare main SHA and refs, clone to a trusted workstation.
3. On an approved workstation create a private folder outside any Git working tree, with source/, references/, artifacts/, evaluations/, handoffs/. Pair existing Syncthing devices through their authenticated UIs; share only this folder. Workstation send-only, server receive-only for the initial one-writer pilot; enable modest server file versioning, e.g. simple keep 2, monitor disk usage including versions. Set minimum free disk space to 10 GiB (or equivalent in installed UI); initial content target 1 GiB, not a hard quota. Test with a small synthetic file and SHA-256 on each host. Never synchronize live Git repos, databases, credentials, app configs or backup repositories this way. Receive-only is not deletion protection; independent backups remain required.
4. Monitor available RAM, swap-in/out, disk, and other services while syncing. Do not run builds on the host. Expand only after stable pilot and restore verification. Nextcloud is optional later if memory and storage headroom allow; cloud-agent access still requires a separately authorized supported integration.

References: https://forgejo.org/docs/latest/user/repo-mirror/ ; https://docs.syncthing.net/users/foldertypes.html ; https://docs.syncthing.net/users/versioning.html ; https://docs.nextcloud.com/server/stable/admin_manual/installation/system_requirements.html .

## 1. Server preflight
SSH from a trusted Tailscale-connected device with your existing account. Clone the public holder as an ordinary user:
```sh
git clone https://github.com/khantroll/RPG_Publishing_Holder.git
cd RPG_Publishing_Holder
python3 infrastructure/citadelraven/pilot.py audit
```
If already cloned, fetch/pull normally. Audit is read-only. Review actual data mounts and app list; use YunoHost admin UI to inspect app info. Inspect actual Forgejo repository storage and existing backups. Never paste passwords, tokens, app configs, private IPs or full Tailscale status into chat. If old Nextcloud data or backups exist, inventory and decide on restore before installing a new instance. Do not overwrite/remove old data.

Budget: preserve at least 10 GiB free on each relevant filesystem; cap initial Nextcloud project storage at 5 GB via dedicated account quota (including consideration of other users, versions, trash and DB overhead); mirror GitHub inventory approximately 2.08 GiB before LFS/attachments, but only the pilot initially. No CI on server. Independently back up Git, DB, app settings, LFS/attachments and Nextcloud data to another disk/host; don't store sole backup on same volume. Check available space before each expansion.

## 2. Forgejo pilot
In Forgejo, create a dedicated least-privilege user/token with repository read/write rights for the pilot (migration authorization depends on installed version). Use Forgejo's own web UI migration page if API fields differ, private repository + pull mirror, source https://github.com/khantroll/RPG_Publishing_Holder.git, refresh 8 hours. Do not import issue/PR metadata, releases or LFS as part of pilot.

Or run from the server (replace URL and data path with actual values, not examples):
```sh
python3 infrastructure/citadelraven/pilot.py mirror --url https://git.example.org --data-path /actual/forgejo/repository/storage
python3 infrastructure/citadelraven/pilot.py mirror --url https://git.example.org --data-path /actual/forgejo/repository/storage --apply
```
Token entered locally using hidden prompt; not stored. No insecure TLS override, no redirects. If YunoHost SSO intercepts API, stop and use configured authenticated access or UI; never bypass auth or globally allow anonymous access. Script validates existing mirror before doing anything, creates only one private pull mirror after explicit confirmation, then compares main branch SHA against GitHub. API behavior depends on installed version; no live API test yet. If branch differs, inspect mirror sync. Compare all refs separately using authenticated git ls-remote, then perform a test clone. Do not switch remotes or push to mirror.

## 3. Nextcloud
After preflight and independent backup, install via YunoHost webadmin Applications > Install > Nextcloud, or interactively:
```sh
sudo yunohost app install nextcloud
```
Use existing valid HTTPS domain/path chosen by you (not Forgejo's URL); keep access restricted to the intended users. Avoid opening ports. If reinstalling, decide on restoring old data before proceeding. Configure dedicated project account with 5 GB quota and create an app password from its security settings. Use separate app passwords for agents/devices and revoke when no longer required. Verify SSO and WebDAV work without disabling authentication or TLS.

```sh
python3 infrastructure/citadelraven/pilot.py storage --url https://cloud.example.org --user YOUR_PROJECT_USER
python3 infrastructure/citadelraven/pilot.py storage --url https://cloud.example.org --user YOUR_PROJECT_USER --apply
```
The first command authenticates and checks WebDAV root; the second creates private account folders and a tiny synthetic test file, reads it back and prints SHA-256. No credential storage, no overwrite of proof paths. This verifies transport, not access isolation; separately test with a second user and check no sharing links exist. Existing directories are reused, not deleted. Real project upload is a later explicit action.

## 4. Artifact contract
Nextcloud: Projects/RPG_Publishing_Holder/{source,references,artifacts,evaluations,handoffs}. Originals immutable; generated builds use dated/run-ID folders. Store relative private path, SHA-256, bytes, UTC time, source revision, license/visibility and creation tool version in a private manifest. Public Git may include only non-sensitive evidence summaries, never signed URLs, passwords or private file contents. Keep private manifest in Nextcloud. On XENOS use authenticated Nextcloud desktop client or WebDAV; do not commit synced private directories. First restore prior Black Pyramid source/PDFs only after access and quota checks; user retains originals. Verify local hash against readback and record restore evidence.

## 5. Gate before scaling
- Actual disk/mount audit and old-data check recorded.
- Private pilot mirror created, heads/all refs compared, test clone succeeds.
- Nextcloud folders and proof readback, quota and sharing tested.
- Independent backup and a test restore completed.
- Cloud agents continue on GitHub until a secure supported gateway is configured. Tailnet access for local agents only; no public unauthenticated MCP or broad admin token. Evaluate read-only access first, scoped write later. No gateway deployed in this phase.
- Then batch remaining repositories by size, use least-privilege GitHub read credentials only for private mirrors, verify each. LinuxMCE alone ~1.94 GiB; leave it last. LFS/releases/metadata require separate inventory and backup. No destructive migration.

References: https://forgejo.org/docs/latest/user/repo-mirror/ ; https://apps.yunohost.org/app/nextcloud ; https://docs.nextcloud.com/server/stable/user_manual/en/files/access_webdav.html . Verify the installed version and local API docs before applying.

## 6. Deployed configuration and verification (2026-12-17)
Artifact sync uses the Syncthing profile above; Nextcloud is deferred. Device IDs, addresses, hostnames and server paths are deliberately not recorded here.

| Setting | XENOS (workstation) | Citadelraven (server) |
|---|---|---|
| Syncthing version | 2.2.0 (winget package, starts at sign-in, UI on loopback) | 2.1.3 (existing install, UI on loopback) |
| Folder ID | `rpg-publishing` | `rpg-publishing` |
| Folder type | Send Only | Receive Only |
| File versioning | none | Simple, keep 2 |
| Minimum free disk | default | 10 GiB |

Folder layout: `source/`, `references/`, `artifacts/`, `evaluations/`, `handoffs/`, outside any Git working tree. No workstation firewall rules were added; other shared folders and devices on the server were not changed. The server configuration was backed up before the change.

Observed:
- Devices connected; one synthetic test file arrived with a matching SHA-256.
- Test file SHA-256 on both ends: `0a17b841a501343225c70211caf7c409084354f89469987deb35dd694d015708`.
- After sync: server about 800 MiB RAM available, 716 MiB swap in use with no swap activity in a short sample, 23 GiB disk free. The workstation CPU was at 100% from unrelated work.
- Deleting the test file on the workstation removed it from the server and left one copy in the server's version store.
- The Forgejo repository is a private pull mirror; its `main` matched GitHub at `a548d01`.
- Not yet verified at this point: other refs, a test clone, and backup/restore.

Undo: remove the `rpg-publishing` folder and the workstation device in the server's Syncthing UI; on the workstation delete the sign-in task and uninstall Syncthing. Receive Only with versioning is not a backup.
