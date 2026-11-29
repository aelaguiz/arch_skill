# Finding AI Manager history across Amir’s machines

## What an agent should do

Given a session ID and no machine, find the machines that hold its transcript before opening it. Given “what did I ask Antigravity on the Studio yesterday?”, search the Studio directly. Given “which machine had that conversation about the badge?”, search the named runtime and time window on the fleet and bring back evidence with a machine and a session ID. Keep ordinary local history work local. The skill owns retrieval. AI Manager owns session creation, isolation, and continuity. The machines skill owns the inventory, aliases, SSH routes, and exclusions.

## Changes to make

1. **Account history.** Inspect the launcher’s on-disk paths for Claude, Codex, and native Antigravity. Use existing transcript and metadata stores across account homes by default. Preserve explicit single-home overrides. Resolve shared Codex history without losing the shared SQLite index when the calling session has an account-specific CODEX_HOME. Include retained Antigravity history from retired accounts, exclude temporary login directories, and prefer the full native transcript. Reading old work must never create a login, resume a session, or use account credentials.
2. **Find the owner before opening a transcript.** Add a filename-only lookup by ID or prefix across eligible machines from the installed machines inventory. Return every matching machine and runtime, including copies and prefix collisions. Make the next read command directly usable. Do not guess a host when only some machines answered.
3. **Search on the right machine.** Route the existing read, search, sessions, prompts, commands, goals and result-detail operations to a named machine or alias. Allow bounded discovery across eligible machines. Preserve the caller’s project relative to its home across macOS, Linux, and different login names. Keep result files on their originating machine and route follow-ups back there. Bound parallel SSH calls, distinguish unavailable hosts from empty results, and keep stdout usable for JSONL clients.
4. **Teach the shortest path.** Update the trigger description, first examples, storage map, CLI reference, and investigation playbook. Review them as an agent given an ID, a machine nickname, an unknown machine, or a live-status request. Leave live status with AI Manager. Keep machine names and routes in the machines skill alone.

## How to test and publish

- Exercise the installed helper’s normal CLI entry point against temporary native and managed account homes. Include Claude account rotation, shared and separate Codex stores, native and managed Antigravity, retained and staging directories, single-home narrowing, copies, and shortened transcripts.
- Run routing tests with fixture inventory and SSH. Check aliases, the excluded personal machine, duplicate IDs, missing hosts, numeric exit status, JSONL, project paths with spaces and different home prefixes, and commands printed for reading or reopening a result.
- Run the existing history suite once the implementation is ready. Check skill discovery with the repository’s skills CLI. Exercise a real AI Manager Antigravity session using ordinary defaults and a real remote lookup. Keep personal transcript text out of reports.
- Push the reviewed package and plan to arch_skill main. Use the amir-publish workflow and devcluster’s install and verification. Verify the actual installed package against the published files on each eligible machine, and exercise routing from the installed helper.

## Local acceptance

All 27 helper tests passed. The installed-skills discovery command listed the updated agent-history description. On M5, the implementation listed sessions and found transcript IDs for each of Claude, Codex, and native Antigravity using default store discovery. A real Antigravity session from the enrolled account also opened by ID without an account path. The routing fixture exercised the same CLI and worker protocol with separate home directories, an offline host and the personal-machine exclusion.
