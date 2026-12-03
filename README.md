# arch_skill

This repo ships installable agent skills centered on the arch suite for Codex CLI, Claude Code, Gemini CLI, and the Antigravity CLI (`agy`).

## Community

- License: [MIT](LICENSE)
- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md)
- Security: [SECURITY.md](SECURITY.md)
- Code of conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- Support: [SUPPORT.md](SUPPORT.md)

The live arch suite is:

All fixed-scope lanes use the same scope law: initial architecture may include
only the smallest evidenced same-contract convergence closure, scope is signed off
before implementation, and later expansion requires explicit human approval.
Workers and reviewers cannot create scope; the cynical reviews hard-fail
unauthorized scope cycling.

- `arch-step` — the broad full-arch execution surface; owns the full staged workflow, an approved Scope and Simplicity Contract, extended helper passes, receipt-gated `auto-plan`, implementation-frontier `implement-loop`, re-entrant `full-auto`, compact `status`, and guided `advance`
- `arch-step-goal-prompt` — writes Markdown-backed goal prompt files for ArcStep `auto-plan`, `implement-loop`, `auto-implement`, and `full-auto` runs without copying the controlling plan into a second source of truth
- `miniarch-step` — the trimmed full-arch surface; keeps canonical arch docs, the same approved scope contract, phasing, doctrine-only `full-auto`, and native goal-mode auto flow without the broader `arch-step` helper surface
- `arch-docs` — standalone docs-audit and cleanup skill; owns topic-first stale-doc cleanup, consolidation onto canonical docs, working-doc retirement, and native goal-mode `auto` docs cleanup
- `arch-mini-plan` — one-pass canonical mini planning that hands follow-through to `miniarch-step` or `arch-step`
- `lilarch` — compact 1-3 phase feature flow
- `bugs-flow` — evidence-first bug analyze/fix/review flow whose analyze stage signs off the smallest same-contract fix closure before code
- `bottom-up-diagnostic` — rebuilds aggregate statistics from constituent population evidence; not a software bug diagnosis or repair workflow
- `audit-loop` — exhaustive map-first repo audit loop with a root audit ledger, mandatory post-change self-audit, and native goal-mode `auto` continuation
- `comment-loop` — exhaustive map-first repo comment hardening loop with a root comment ledger and native goal-mode `auto` continuation
- `audit-loop-sim` — exhaustive map-first real-app automation audit loop with a root simulator ledger, mandatory post-change self-audit, and native goal-mode `auto` continuation
- `north-star-investigation` — math-first investigation loop
- `hill-climb` — explicitly selected, autonomous budgeted hill climb that keeps improving one number across sessions and restarts, learning as fast as it can: it starts by interviewing the owner (what it is for, which earlier work to use, what counts as success, what it may spend and change) and researching before it spends anything, then runs on a charter, a spreadsheet and a researched library of competitors and inspiration, with ideas drawn from that research, each creative made from what inspired it, every test planned and checked by fresh one-job agents before money moves, what people say about live items weighed beside the numbers, variations cut from their parents' saved recipes, as many items at once as the money can learn from, leans acted on at directional confidence and steering the next tests, exploring that never stops, progress reports on a schedule that ask nothing, and nothing asked of the owner after the interview except more money (Claude Code and Codex)
- `arch-flow` — read-only "what's next?" router for arch docs
- `arch-skills-guide` — explains the suite and recommends the right live subskill
- `arch-epic` — approved multi-plan orchestration around `arch-step`: same-host planner, worker, and critic roles prefer new clean native children with exact-role repair resume; the explicit external harness remains available for deliberate provider, exact-model/profile, lifecycle, isolation, automation, or receipt benefits

Use `miniarch-step` when the work still needs a real full-arch artifact and auto continuation, but you want the trimmed command surface instead of the broader `arch-step` helper surface. Use `arch-step` when the work is broader, more ambiguous, or needs the full helper surface.

Other shipped skills are:
- [`sentry-triage`](skills/sentry-triage/SKILL.md) handles recurring Sentry noise, duplicate error grouping, explicit archive policies, and verification that actionable alerts remain eligible. It uses connected tools first and documented API or browser access for operations the connector does not expose.
- `agent-definition-auditor` — cold-reader scoring and findings for `AGENTS.md`, `CLAUDE.md`, `SKILL.md`, `SOUL.md`, system prompts, and other agent-definition markdown
- `agents-md-authoring` — writes, revises, and audits `AGENTS.md` and `CLAUDE.md` files as a few intuitions instead of a pile of rules
- `prompt-authoring` — writes, edits, refactors, and audits prompts, reusable prompt contracts, Markdown-backed Codex goal prompt files, and paste-sized `/goal` mission briefs
- `browseros` — the house contract for all browser work in BrowserOS neo (the `browseros-neo` MCP server), on top of neo's own installed `browseros-neo` tool skill; owns profile binding and verification, never taking the user's focus, logins/SSO/OAuth placement in the Work profile, acting only on the agent's own tabs, proof, timeout recovery, secrets, and cleanup of task-created pages and windows
- `chatgpt-web` — explicit ChatGPT web-provider/browser lane with optional attachments; writes each submission from the matching family in `references/consultation-templates.md` in the user's voice with sources attached whole (no verdict token, answer cap, scope fence, or SHA pin), defaults to a new clean conversation, continues an exact conversation only when requested, and defaults to Pro with Extended thinking unless the user specifies another mode or effort
- `skill-authoring` — writes, edits, refactors, and audits prompt-first reusable agent skill packages
- `intuition-building` — shows what an intuition is, how to build one, what it is not, and when a plain rule is right, with like-this and not-like-that examples, for any agent writing guidance another agent will learn from
- `herdr-helper` — higher-level Herdr workflows that safely reconstruct workspaces across sessions, preserve exact resumable agent continuity when available, verify the destination, and require confirmation before removing the source
- `save-point` — saves every agent session running in Herdr on this machine (live resume ids, unsent drafts, live work, ssh panes, detached jobs) in seconds, optionally stops them all, and resumes them from the save point, including across a computer restart
- `figma-best-practices` — prompt-only Figma file-craft doctrine for creating, auditing, or repairing structurally honest Figma files, libraries, variables, components, Dev Mode prep, Code Connect mapping, and Make/Sites/Buzz/Slides/MCP readiness
- `fal-ai-tools` — prompt-first fal.ai tool workflow for model discovery, schema and pricing lookup, file upload, background removal, media generation or editing, inference, polling, and result receipts using MCP when available and SDK/HTTP fallback otherwise
- `transcribe-audio`: transcribes local recordings to verified plain-text files with live OpenAI transcription-model discovery, transport adaptation, ordered chunking, requested parallelism, and secret-safe API use
- `flutter-reference` — doctrine-only Flutter app and game-building reference for architecture, Dart style, state management, lifecycle, performance, testing, CI, accessibility, localization, security, platform integration, and Flame/game-loop guidance
- `eli10` — optional source-retained response-style skill; it is not installed by default
- `eline` — optional source-retained response-style skill (Explain Like I'm a New Engineer) that briefs a competent engineer who is new to the system; it is not installed by default
- `pr-authoring` — writes and publishes high-quality GitHub pull requests from real repo changes, including an anchor-based approved-scope receipt for plan-backed work
- `pr-review-followthrough` — explicit-invocation follow-through loop for an already-open GitHub PR: polls review feedback and checks, classifies comments against the approved plan scope, replies on-thread with accept/decline/escalation rationale, pushes authorized fixes to the same branch, and stops at merge-ready
- `issue-to-pr` — explicit issue delivery through two seats the user names at invocation (a primary that writes the plan and takes the early review rounds, a final that checks the plan once and reviews the PR once; Pro holds both by default), with delegated implementation; the parent reviews every deliverable and changed code line; CI last
- `epic-to-prs` — explicit epic delivery with the same primary and final seats shared across issues (the primary plans and reviews batches, the final checks the plan and reviews the stack), independent issue delegation, and parent-owned integration and direct review
- `milestone-to-pr` — explicit delivery of a spec milestone (several issues) as one PR per repo, held to one north star: the user gets what they asked for, working, as soon as it can be done. The final seat writes the plan in one round and reviews the whole milestone once at the boundary beside the real check and CI; issues land as commits with a clean primary read each; an `intent-police` child holds the user's words against the plan, review findings and done-claims; delegated implementation, never merges
- `commit-history-authoring` — rewrites the current branch's branch-span commit messages from its nearest parent branch into informative history while preserving commit boundaries, patches, trailers, and backup recovery; it never pushes rewritten history
- `amir-publish` — personal shortcut for publishing this skills repo across Amir's usual machines
- `codex-cleanup` — dry-run-first local cleanup skill for stale `~/.codex` state that relieves multi-instance SQLite/WAL and log bloat without touching live config or credentials
- `disk-cleanup` — moved to devcluster, which runs one cleanup on every machine each night ([devcluster#28](https://github.com/aelaguiz/devcluster/issues/28))
- `codex-babysit` — optional source-retained skill for watching an already-running Codex goal-mode tmux pane; it is not installed by default
- `codex-review-yolo` — external Codex `-p yolo` reviewer for substantial diffs, plans, docs, and completion checks, with live `--json` stream logs and strict `approve | not-approved | inconclusive` verdicts
- `fresh-consult` — transport-neutral clean read-only opinions: ordinary same-host reviews use clean native children, while cross-provider or otherwise deliberate external lanes keep exact model/profile resolution, strict verdicts, resumable follow-ups, and receipts
- `unblocker` — long-lived end blocker and authorizer for a run: armed with the user's high-level intent and plan, it kills self-imposed approval gates (the run starts authorized), decides real blockers from plan intent with Pro escalation for major problems unresolved by local reasoning, keeps a decision log, and reserves only production surfaces and genuinely user-owned matters for the user
- `intent-police` — long-lived read-only advocate that derives the user's intent from their verbatim words, keeps an on-disk intent ledger, classifies direction changes as micro-adjustment versus fundamental shift, filters other agents' review findings for scope creep, and gives blunt subtraction-only alignment feedback at decisions, post-review, and done-claims
- `paired-reviewer` — explicit-invocation long-lived reviewer for the session you are in: starts one reviewer on another model as a resumable session as soon as there is work to review, resumes it every period (30 minutes by default) with one prompt in the user's voice; the reviewer doesn't trust the session's judgment, checks its plans, numbers and idea of done against the user's own words from where the work started, and judges the work as if the time and money were its own, and the session acts on what holds up, keeping each change it takes where it rereads it at every check-in; the reviewer keeps its own notes and scratch work and leaves the session's work alone
- `agent-watcher` — explicitly selected out-of-loop monitor for Amir's live coding-agent sessions: discovers active Codex, Claude Code, and Prime sessions, dispatches one cheap watcher sub-agent per session on a per-watcher rest interval, keeps an intent artifact and provenance ledger per session, and alerts (macOS notification, sound, optional Slack) when work drifts from what Amir asked, when an agent claims authorization he never gave, or when an agent self-blocks on nothing; read-only, never messages the watched sessions
- `delegated-implementation` — reusable execution contract: Astra delegates code and tests to GPT-6.2 Sol high, Fable to Opus 5; the parent owns requirements, every deliverable's direct review, and all skill authorship
- `agent-delegate` — explicit external editful worker/session adapter for cross-provider, load-bearing exact model/profile, durable-session, process-isolation, automation, or receipt benefits; ordinary same-host work uses native children directly
- `model-routing` — chooses the model and thinking level for a helper before it starts: teaches, with examples, which helper work runs as well on the same strong model at a lower thinking level in a fraction of the time, and leaves the rest on the user's choice or the default
- `model-eval` — evaluates a new model or thinking level for helper work and updates `model-routing`: runs only the new model, in a sandbox, on the last back-test's real helper tasks, has blind judges chosen for the comparison score its answers against each brief beside the stored answers of today's picks, and changes the router where the result holds up
- `plan-audit` — prompt-first generic audit for existing planning artifacts plus plan-backed implementation code review; verifies human scope provenance and the pre-approval minimal convergence closure, never adds scope from audit, and blocks unauthorized built scope without running tests or dictating workflow
- `plan-implement` — prompt-first plan-backed implementation loop that advances only through the approved frontier, dispositions warm-review findings before repair, subtracts unauthorized work, and keeps plan/audit/implementation logs and proof freshness aligned
- `plan-interview` — evidence-grounded intent interview that educates itself first (facts and a blank template, never a pre-drafted plan), then interviews breadth-first in plain non-jargon English with investigate-and-return cycles to produce an approved Intent Pack — journey maps, UX delta with visual references, numbered plain-language requirements, non-goals, an in-interview-approved test grid, definition of done, execution policy, autonomy contract — closed by a decision table and a steerable plan-step gate defaulting to `arch-mini-plan`
- `conductor` — prompt-first plan-or-outcome conductor with an executive shaping stage, parent-owned scope judgment and cynical review, and a parallel worker fleet defined by a pinned model and thinking level: native children when the host can pin that profile, external `agent-delegate` sessions when it cannot; its explicit Terra shortcut remains the deliberate external exact-model/worktree/PR lane
- `agent-history` — reads local Codex, Claude Code, Pi, Prime Agent, or Antigravity CLI session history: opens one session by its id from any AI Manager account folder and shows what it did in order, follows a continued session back to where the work started, lists what the user wrote across that chain (`read --yours`) and names the memory and instruction files holding their standing rules, and searches for prior prompts, goals, commands, corrections, tool use, child-agent work, and timelines from natural-language asks, using bundled read-only JSONL/SQLite helpers and concise evidence summaries
- `model-consensus` — prompt-only parent-relayed dialogue between two exact participants, resolving native or external transport separately for each, resuming each exact handle across rounds, and converging or exposing the smallest unresolved decision
- `contact-sheet-builder` — builds quick local contact sheet PNGs from existing images, folders, globs, or attached local image paths using a lean prompt contract plus one Pillow renderer; defaults to dense labeled sheets, dynamic near-native edge-to-edge canvas sizing, safe temp output, Preview opening on macOS, and concise receipts
- `fc-branded-pdf` — converts Markdown or document content into local FC / Poker Skill branded PDFs using bundled letterhead CSS, logo assets, and a local Markdown-to-PDF renderer; it verifies the rendered file and does not upload or archive to Drive
- `cf-share` — shares or updates local artifacts without caching, preserving an existing URL when requested; uploads files or directories to the team's `fc-share` Cloudflare R2 bucket and returns a public unguessable `https://share.fun.country/<slug>/...` URL; requires a secret env file at `~/.config/cf-share/env` (token scopes and setup in the skill's `references/setup.md`)
- `youtube-channel` — runs Poker Skill's YouTube channel through YouTube's Data, Analytics and Reporting APIs instead of YouTube Studio with one bundled helper (`scripts/yt.py`): uploads and scheduled releases, every video setting, captions, playlists, comments, the channel page, analytics and bulk reports, and public lookups of other channels; teaches that anything viewers can see is the channel owner's call; requires `python3` and the channel's signed-in grant (setup in the skill's `references/setup.md`)
- `cynical-code-review` — prompt-only skeptical implementation-integrity review that also reconstructs human scope provenance and hard-fails unauthorized scope ratchets/cycling as `not-approved`, normally targeting subtraction
- `cynical-architecture-review` — prompt-only subtraction-first review that requires durable concepts to trace to human scope or the approved initial closure and hard-fails architecture made "required" through review cycling as `not-approved`
- `cynical-cruft-removal` — prompt-only skeptical cleanup review that treats current reachability as separate from authorization and reports scope-laundered live code/tests/config/docs/dependencies as a `cruft-found` deletion cluster
- `exhaustive-code-review` — prompt-only exhaustive review driven by a bundled catalog of specific checks; when the user names a worker type or count, deals the catalog slices across that many clean native review children while the parent verifies every finding and owns the verdict; approved-scope discipline and a saved artifact under `/tmp/exhaustive-code-review/`
- `thermo-nuclear-code-quality-review` — vendored Cursor Team Kit rubric for unusually strict maintainability reviews focused on code-judo simplification, 1k-line file growth, spaghetti branching, abstraction boundaries, and structural quality
- `startup-pragmatism` — invokable early-stage startup reality check that snaps an agent out of proof/receipt/perfection-maximizing behavior and into 3-person seed-stage operating mode: self-check against eight trace-mined anti-patterns, run the four-question rigor budget (reversibility, cost of wrong vs slow, information available, learning per unit time), and reply with a cut list, a forced decision at current information, and where rigor is still owed
- `overbuild-audit` — one-pass audit of a plan or an implementation against what the user actually asked for: quotes the ask, traces every piece to it, weighs the rest against six families of overbuild (scope, size and shape, old stuff kept alive, hiding failure, proof and tests, process and prose), and returns a cut list with the simple version of each piece; subtraction only, never cuts asked-for scope. issue-to-pr, epic-to-prs, conductor, the arch planners, plan-implement, and bugs-flow run it on their plan and diff; the review skills use its type catalog
- `stepwise` — diagnostic orchestrator for ordered multi-step processes defined in another repo's doctrine; uses a new clean same-host native worker and critic when capable, resumes the exact worker for repair, and retains its subprocess machinery as the deliberate external lane
- `spreadsheet-formatting` — makes Google Sheets and Excel workbooks readable, consistent, and formula-driven for a human reader
- `readable-reports` — writes, rewrites, or audits reports, status updates, decks, sheet notes, and status answers so a smart, busy expert can parse them in one pass: full sentences, every thing named with its code after it, every PR or issue a labeled link, every status with its cause and next step, numbers with their comparison, answer first, no report-about-itself
- `deck-authoring` — builds and revises Google Slides decks for Amir in the Poker Skill Cobalt template that he can flip through and understand cold: the answer first, parts opened by section dividers, one point per slide, the real screen, chart, or mock on the slide, today beside every proposal, plain words, only checked facts; it sends a usable draft fast instead of polishing, after one render-and-look pass and one clean cold read, and `readable-reports` does the words pass
- `decision-deck` — puts approvals and choices to a person as one interactive HTML deck per round, one decision per slide with the exact thing being decided (pictures, a redline, a chart, a table, or a video clip that plays on the slide) and the options as one-click buttons; every click and comment lands in an append-only ledger that the asking agent watches, acts on, and reports back onto the slide, and a plain-text copy of each ask goes in the chat message so the answer can come from there too; bundled stdlib server plus a Playwright layout checker

Examples in this repo use Codex `$skill` notation. In Claude Code, invoke the same skill as `/skill`.

## Invocation

Codex's elective workflows are chosen explicitly with `$skill-name`.
Ordinary work does not activate a planning lifecycle, persistent loop, or
specialist review. Required task helpers remain available; see the
[usage guide](docs/arch_skill_usage_guide.md) for boundaries and the package's
`agents/openai.yaml` for its Codex invocation policy.

## Install

```bash
git clone git@github.com:aelaguiz/arch_skill.git
cd arch_skill
make install
```

This installs the live skill surface to `~/.agents/skills/`, removes old
arch_skill-owned Codex and Claude hook entries from previous installs, removes
older `~/.codex/skills/<skill>` mirrors, and also installs the Claude Code and
Gemini CLI skill directories. Whenever `~/.gemini/` exists, the Gemini CLI's
skill set is also installed to `~/.gemini/config/skills/`, where `agy` looks
for skills, with each `SKILL.md` frontmatter kept because `agy` requires it,
so an `agy` installed later already has its skills; machines without
`~/.gemini/` are skipped. When a Hermes Agent home exists, the same
surface is mirrored into every existing Hermes skill root
(`~/.hermes/skills/` and each `~/.hermes/profiles/<name>/skills/`) under the
`arch_skill/` category directory; machines without Hermes are skipped
automatically. Source/build internals
(`build/`, `prompts/`, `__pycache__/`, `*.pyc`, and hook cleanup helpers) are
pruned from installed skill packages. The
`thermo-nuclear-code-quality-review` package is sourced unchanged from the
vendored Cursor Team Kit plugin at
`vendor/cursor/plugins/cursor-team-kit/skills/`; the installer copies only that
skill package, not Cursor Team Kit agents or rules. Codex additionally receives
the local invocation metadata at
`skills/thermo-nuclear-code-quality-review/agents/openai.yaml`; vendor content
and Claude/Gemini invocation remain unchanged.

Agent-using skills share one runtime contract, installed at
`~/.agents/skills/_shared/agent-orchestration-policy.md`,
`~/.claude/skills/_shared/agent-orchestration-policy.md`, and
`~/.gemini/skills/_shared/agent-orchestration-policy.md`, plus
`~/.gemini/config/skills/_shared/agent-orchestration-policy.md` where `agy` is
installed. It prefers host-native children
for ordinary same-host work, requires explicit clean/bounded/full starting
context and resume/replace semantics, and keeps external sessions available
when their provider, exact model/profile, lifecycle, isolation, automation, or
receipt benefit is worth the added process and integration cost. This is a
reasoning policy, not an external-process ban or fixed concurrency rule.

Automatic skill modes now rely on the host's native goal-mode continuation. Use Codex `/goal` or Claude Code `/goal` when you want a skill to keep moving across turns until its proof bar is met. This package no longer installs `Stop` or `SessionStart` hooks.

For reviewed Codex-only changes, copy exact files through the existing installer:

```bash
make agents_install_files FILES="bottom-up-diagnostic/SKILL.md bottom-up-diagnostic/agents/openai.yaml"
```

Paths are relative to `skills/`. This target preserves replaced versions in
`~/.agents/skill-backups/`, copies only named files, and leaves other packages,
hooks, and runtimes untouched. Restart Codex to reload the changed catalog;
file parity alone does not demonstrate host selection behavior.

To skip Gemini:

```bash
make install NO_GEMINI=1
```

To skip Hermes Agent propagation:

```bash
make install NO_HERMES=1
```

To skip the Antigravity CLI:

```bash
make install NO_AGY=1
```

Install destinations are `~/.agents/skills/` for Codex,
`~/.claude/skills/` for Claude Code, `~/.gemini/skills/` for Gemini CLI, and
`~/.gemini/config/skills/` for the Antigravity CLI.
[Makefile](Makefile) owns their exact membership.

Codex reads the same installed skill surface from `~/.agents/skills/`. `make install` also removes stale pre-skill command surfaces, removed skill packages, older `~/.codex/skills/<skill>` mirrors, and local source/build internals so runtime routing stays unambiguous.

`arch-loop`, `delay-poll`, `wait`, `code-review`, `codex-babysit`, `eli10`, and `goal-loop` are removed from the live installed surface; `codex-babysit`, `eli10`, and `goal-loop` remain in this repository for manual use, while `make install` and `make remote_install` remove previously installed copies. `eline` is kept in this repository for manual use and is not installed. `plan-conductor` is renamed to `conductor`, and install removes previously installed `plan-conductor` copies. Use native `/goal` for free-form completion, the host's native scheduling/reminder surface for timed waiting or polling, and ordinary host review behavior for generic code review. `pr-review-followthrough` is installed on the agents/Codex and Claude Code surfaces. `agent-history` is installed on every surface, including the Gemini CLI and the Antigravity CLI, so an Antigravity reviewer can read the session it reviews; it covers Codex, Claude Code, Pi, Prime Agent, and Antigravity CLI local history, including Prime child-agent transcripts; `pr-review-followthrough` owns live GitHub PR follow-through with replies and same-branch fixes. `contact-sheet-builder` is installed on all three skill surfaces and requires Python with Pillow at runtime. `fc-branded-pdf` is installed on all three skill surfaces and requires `pandoc` plus Chrome or Chromium at runtime. `cf-share` is installed on all three skill surfaces and requires `curl`, `python3`, and a secret env file at `~/.config/cf-share/env` at runtime. `decision-deck` is installed on all three skill surfaces and requires `python3` at runtime; only its layout checker also needs Python Playwright with Chromium, and Google Chrome for a deck with a video clip. `arch-step-goal-prompt`, `figma-best-practices`, `fal-ai-tools`, `transcribe-audio`, `flutter-reference`, `browseros`, `chatgpt-web`, `fresh-consult`, `intent-police`, `agent-delegate`, `plan-audit`, `plan-implement`, `plan-interview`, `model-consensus`, `model-routing`, `model-eval`, `conductor`, `codex-cleanup`, `cynical-code-review`, `cynical-architecture-review`, `cynical-cruft-removal`, `exhaustive-code-review`, `paired-reviewer`, and `thermo-nuclear-code-quality-review` are installed on all three skill surfaces. `browseros` is the house contract before any BrowserOS neo browser call. `chatgpt-web` applies it for browser mechanics, requires an already logged-in ChatGPT session in a BrowserOS neo consultation profile, and does not automate login.

`herdr-helper` is installed on the agents/Codex, Claude Code, and Gemini CLI
surfaces and requires an installed Herdr CLI at runtime.

External lanes still require the selected local `claude`, `codex`, `agent`,
`grok`, `kimi`, or `agy` CLI at invocation time. Ordinary same-host work uses the active host's
native child system instead. External provider routing remains exact: Codex
runs OpenAI model ids and Fugu profiles, Claude Code runs supported Claude
models, Cursor Agent runs `composer-2.5-fast`, natural Grok requests use
`grok-4.6`, Kimi Code uses `kimi-code/k3`, and the Antigravity CLI (`agy`)
runs Gemini models, `gemini-4-carbon` at `high` by default (`gemini-4-argon` when Argon is named); model ids never cross
runtimes, so the Claude and GPT-OSS models `agy` also lists are never routed
through `agy`.

`agent-delegate` owns external editful sessions and receipts. `fresh-consult`
and `model-consensus` select native or external transport per role while
preserving exact continuation. `plan-implement` is the parent-implemented
native lane; `stepwise` and `arch-epic` are transport-neutral orchestrators
with deliberate external modes, while `conductor` runs a cheap pinned worker
fleet on whichever lane can hold that model and thinking level. The cynical and exhaustive
reviews use clean native read-only slices and remain prompt-only.

### Remote install

```bash
make remote_install HOST=user@host
```

### Verify

```bash
make verify_install
```

This validates the installed active skill surface, including the shared agent
orchestration policy under Agents/Codex, Claude, Gemini, the Antigravity CLI
when it is installed, and every existing Hermes Agent skill root; confirms old arch_skill-owned Codex and Claude hook
entries and old `~/.codex/skills/<skill>` mirrors are absent; and confirms
removed packages are absent for the supported runtimes.

Restart your Codex, Claude Code, Gemini CLI, Antigravity CLI, or Hermes Agent session after install so it
reloads skills and drops any hook list cached before install removed old
arch_skill hook entries.

## Shipped skills

### `arch-step`

When explicitly selected, use `arch-step` for broad or ambiguity-heavy full-arch work. It owns the standalone full-arch workflow, including:

- `new`
- `reformat`
- `research`
- `deep-dive`
- `external-research`
- `phase-plan`
- `auto-plan`
- `plan-enhance`
- `fold-in`
- `overbuild-protector`
- `consistency-pass`
- `review-gate`
- `implement`
- `implement-loop`
- `auto-implement`
- `full-auto`
- `audit-implementation`
- `status`
- `advance`

`consistency-pass` is the optional end-to-end cold-read helper before
implementation. It uses two new clean same-host native read-only explorers with
disjoint scope/authority and architecture/proof lenses. They run concurrently
only when host slots and parent integration capacity support it, otherwise
sequentially; the parent alone integrates. `auto-plan` runs the pass after
`phase-plan`, and `Decision: proceed to implement? yes` remains legal only for
a decision-complete artifact with no unresolved plan-shaping decisions.

`auto-plan` is the automatic planning command. The user-facing command is still just `$arch-step auto-plan` in Codex or `/arch-step auto-plan` in Claude Code, with an optional `docs/MY_PLAN.md` argument. `DOC_PATH` is always the planning ledger. It resumes from the first incomplete stage through `research`, `deep-dive` pass 1, `deep-dive` pass 2, `phase-plan`, and `consistency-pass`, and each stage command must write a generated receipt through `skills/arch-step/scripts/arch_stage_gate.py`. Marker-only plan text is not enough to unlock the next stage. `auto-plan` emits the `implement-loop` handoff only when the receipt gate is ready and the artifact is decision-complete. In native `/goal`, it keeps moving across turns until that proof bar is met or a true blocker stops it. Outside goal mode, it runs one bounded stage and names the exact next command.

`full-auto` is a re-entrant mode, not a new controller. It reads the plan, worklog, and audit block, then routes to the next existing command: `new` or `reformat` when the doc is missing or non-canonical, `auto-plan` while planning is incomplete, `implement-loop` only after the stage receipt gate and `consistency-pass` prove the artifact is decision-complete and ready for implementation, or `$arch-docs` after a clean code audit. It never starts implementation before planning readiness and never bypasses North Star confirmation.

`arch-step` does not have authority to silently cut approved behavior, acceptance criteria, or required implementation work because the agent wants to narrow scope on its own. If repo evidence cannot settle a plan-shaping choice, the skill must ask the user instead of guessing.

Before Section 7 is allowed to harden, `arch-step` should inspect adjacent surfaces tied to the same contract family, source of truth, migration boundary, or parity story, such as sibling formats, readers/writers, examples, fixtures, mirrored config, generated artifacts, or live docs. It should include those surfaces now, assign them to a named later phase, explicitly exclude them, or ask one exact blocker question instead of silently leaving them contradictory.

Compatibility posture is separate from `fallback_policy`. The plan should say whether it preserves the existing contract, performs a clean cutover, or uses an explicitly approved timeboxed bridge. `arch-step` should not assume backward compatibility by default just because it feels safer.

Section 7 phase plans should protect the full destination map while building depth-first. The first working slice should prove one real path through the canonical owner path and highest-risk seam; later phases should expand along named axes. Phase count follows proof gates, dependency edges, reversibility or migration boundaries, and user-review boundaries rather than a preset number. New phase plans should use an explicit `Checklist (must all be done)` plus `Exit criteria (all required)` so a phase cannot be called complete while planned obligations are still implicit.

`implement-loop` is the automatic implementation-frontier delivery command. `auto-implement` is an exact user-facing synonym. The user-facing command is `$arch-step implement-loop docs/MY_PLAN.md` or `$arch-step auto-implement docs/MY_PLAN.md` in Codex, and the same `/arch-step ...` command in Claude Code. It first requires `arch_stage_gate.py ready` to pass, then runs the current approved ordered implementation frontier: the earliest incomplete or reopened phase plus later phases whose prerequisites and proof gates are reachable in this arc, then runs `audit-implementation`. Named later expansion is not current missing work until its proof gate is due; silent removal from the destination map is still a scope cut. In native `/goal`, it keeps implementing and auditing until the audit is clean or a true blocker stops it. Outside goal mode, it runs one bounded implementation/audit cycle and names the next command.

If the user says "do the full arch flow," "continue this architecture doc," or "audit implementation against the plan," the right live skill is `arch-step`.

### `arch-step-goal-prompt`

Use `arch-step-goal-prompt` when the user wants a durable Markdown goal prompt file for an ArcStep run rather than executing ArcStep immediately. It takes a rough ask plus an optional canonical `DOC_PATH`, writes a goal prompt for `$arch-step auto-plan`, `implement-loop`, `auto-implement`, or `full-auto`, points to source truth by path, and adds false-finish and reviewer gates without copying the plan into a second source of truth. It is prompt-only: no scripts, runners, controllers, or harnesses.

### `miniarch-step`

When explicitly selected, use `miniarch-step` when the work still needs a canonical full-arch doc, phased execution, and native goal-mode auto flow, but does not need `arch-step`'s broader staged helper surface. It keeps the trimmed command surface without changing the full-work posture.

It keeps the same full-arch artifact shape and the same clean-audit handoff to `arch-docs`, but with a shorter command surface:

- `new`
- `reformat`
- `research`
- `deep-dive`
- `phase-plan`
- `auto-plan`
- `implement`
- `implement-loop`
- `auto-implement`
- `full-auto`
- `audit-implementation`
- `status`
- `advance`

`miniarch-step auto-plan` is the automatic planning command for the trimmed full-arch surface. `DOC_PATH` is the planning ledger. It resumes from the first incomplete stage through `research`, `deep-dive`, and `phase-plan`, then emits the `implement-loop` handoff when the plan is decision-complete. In native `/goal`, it keeps moving across turns until that proof bar is met or a true blocker stops it.

`miniarch-step full-auto` is also doctrine-only and re-entrant. It routes over the existing miniarch `auto-plan` and `implement-loop` commands, but it does not add or invoke `consistency-pass`; before implementation it must use the normal miniarch section-quality readiness bar to confirm the artifact, research, deep dive, and phase plan are strong enough to proceed without guessing.

`miniarch-step implement-loop` and `miniarch-step auto-implement` share the same
implementation-frontier delivery command. They use a new clean native auditor
for each independent gate when the host supports it. `gpt-6.2-sol` with
`xhigh` is a preference only when the native schema can select and confirm it;
otherwise the audit uses inherited native capability without claiming a model
it cannot prove. An external exact-model audit remains available when that
identity is genuinely load-bearing and worth the added process cost.

Use `miniarch-step` when the work needs full-arch execution but does not need `arch-step`'s broader helper surface.

### `arch-epic`

When explicitly selected, use when one goal is too large for a single `arch-step` plan and should be decomposed into approved, ordered sub-plans. The epic doc owns the raw goal, decomposition, inter-plan gates, sub-plan DOC_PATHs, and append-only orchestration history; each sub-plan remains a real arch-step plan.

Interactive and automatic modes preserve the same role lifecycle. A same-host
planner or implementation worker starts as a new clean native child from the
epic/sub-plan artifacts; accepted repair resumes that exact role, while every
independent critic starts as a different new clean child. Same-session
`auto-plan` still requires the real ArcStep receipt gate for each exact
`DOC_PATH`, and `auto-implement` still requires ArcStep COMPLETE plus an epic
critic pass before advancing. The explicit external-harness mode remains
available when its provider, exact model/profile, lifecycle, process/worktree
isolation, automation, or structured receipts are the deliberate benefit;
`run_arch_epic.py` owns only that external invocation and receipt plumbing.

Use `arch-epic` for one epic expressed as ordered arch-step sub-plans. Use
`stepwise` when another repo's doctrine already defines the ordered process.

### `arch-docs`

Use when the job is leaving repo docs healthier: cleaning up stale, overlapping, misleading, or obviously dated docs, updating stale survivors, clarifying confusing docs, and promoting grounded missing truth into evergreen docs. It works in any repo and, after full-arch work, uses the plan/worklog as narrowing context instead of as the whole scope.

With no extra mode, `arch-docs` runs one grounded DGTFO docs-health pass: orient to the repo's doc system, inventory doc-shaped surfaces, group them by topic, ground those topics against code, use git history when staleness or datedness matters, consolidate each topic to one canonical home, update stale surviving docs, clarify confusing docs, and add grounded missing docs when the canonical result is either a standard public-repo doc or a differentiated evergreen doc that deserves its own home. Repo posture is evidence-based: default to `private/internal` when unclear, but in `public OSS` repos treat `README`, `LICENSE*`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, and `SUPPORT.md` as expected standalone docs. Then delete stale, duplicate, or dated one-off truth and repair links or nav for the surviving docs.

`arch-docs auto` is the repeated docs-cleanup mode. In native `/goal`, it runs
a grounded pass, a new clean same-host native review, and repeats until the
docs cleanup is clean or a real blocker stops it. Outside goal mode, it runs
one bounded pass plus review and names the next command.

### `arch-mini-plan`

When explicitly selected, use when the task still needs canonical arch blocks, but the planning should be done in one pass and follow-through should happen later via `miniarch-step` or `arch-step`, then `arch-docs` for later docs cleanup.

### `lilarch`

When explicitly selected, use for contained features or improvements that should fit in 1-3 phases.

### `bugs-flow`

When explicitly selected, use for Sentry/log-driven bug analysis, narrow fixes, and explicit-review-only follow-up.

### `bottom-up-diagnostic`

Choose this population-analysis workflow explicitly to rebuild aggregate
statistics from constituent observations, cohorts, and outliers. Report any
software-defect signal without automatically starting diagnosis or repair;
ordinary bug work follows the repo's required discipline.

### `audit-loop`

When explicitly selected, use for repo-wide audit passes where the agent should exhaustively map the codebase and current proof surface before editing, then rank and attack the biggest real unresolved risks by consequence instead of picking something convenient. Every editful pass must then audit its own diff for safety, downstream consequences, elegance, and duplication before it can count as done.

### `comment-loop`

When explicitly selected, use for repo-wide code comment hardening passes where the agent should exhaustively map the repo, current proof surface, and current explanatory coverage before editing, then rank and attack the biggest shared explanation gaps around contracts, conventions, gotchas, and subtle behavior instead of writing narration wherever it feels helpful.

### `audit-loop-sim`

When explicitly selected, use for repo-wide real-app automation passes where the agent should exhaustively map the app, journeys, and current automation surface before editing, then rank and attack the biggest unresolved automation risks by consequence instead of cashing out on tiny safe test tweaks. Every editful pass must then audit its own diff for safety, downstream consequences, elegance, and duplication before it can count as done.

### `goal-loop` — optional source only

The source remains at `skills/goal-loop/`. It is not installed by default;
`make install` and `make remote_install` remove installed copies. Use native
goal mode for free-form goal work, or `north-star-investigation` for a
quantified investigation.

### `north-star-investigation`

When explicitly selected, use for quantified investigations where ranked hypotheses and brutal tests are the main job.

### `arch-flow`

Use when the question is "what's next?" on an arch-style doc and you want the single best read-only recommendation.

### `arch-skills-guide`

Use when the question is "which arch skill should I use?" or "what is the difference between these live subskills?"

### `agent-definition-auditor`

Use when the user wants a cold-read score, rationale, and prioritized improvements for an `AGENTS.md`, `CLAUDE.md`, `SKILL.md`, `SOUL.md`, system prompt, or other agent-definition markdown.

### `agents-md-authoring`

Use when the user wants to write, revise, or audit an `AGENTS.md`, `CLAUDE.md`, or other always-on instruction file, or to add a lesson or correction to one. The file it writes is a handful of intuitions about the project, built with `intuition-building`, with facts such as commands and paths as plain lines; a new lesson deepens the intuition it belongs to instead of adding a rule, and the docs the file points to are kept saying the same thing.

### `prompt-authoring`

Use when the user wants to write, edit, refactor, or audit a prompt, reusable prompt contract, Markdown-backed Codex goal prompt file, or paste-sized `/goal` mission brief so it fits the user's intent, evidence needs, constraints, stop rules, and output shape without becoming brittle or overbuilt. The user does not need to name a prompt type or mode; the skill infers the shape from normal language. For goal prompts, it prefers Markdown files for substantial source-doc-backed work and paste-sized `/goal` text only when needed, always using source truth pointers, quality bar, evidence, stop rules, and first-class signoff rather than rigid field forms or duplicated plan docs.

### `browseros`

Use before any browser call. Agents do browser work in BrowserOS neo through its `browseros-neo` MCP server; neo installs its own `browseros-neo` skill, which documents the tools, and this skill owns how to use them here: binding and re-verifying the profile with `browser_target`, never taking the user's focus (including how to open the first page in a new window), where logins, SSO, and OAuth pages open (the Work profile, including command-line logins), acting only on the agent's own tabs, observe-act-verify, unknown timeout outcomes, proof selection, secrets, parallel page ownership, and cleanup of task-created pages and windows. Apply it alongside narrower browser-backed skills; for example, `chatgpt-web` owns the ChatGPT workflow while `browseros` owns browser mechanics. It is not for BrowserOS installation or vendor development.

The shared machine has a `Work` profile and a variable number of ChatGPT
consultation profiles, labeled `Pro 1`, `Pro2`, and so on,
with many windows already open. A profile label names a browser profile and
never proves the ChatGPT model. For ChatGPT, only consultation profiles are
eligible; `Work` is reserved for the user and is never a fallback. The skill
requires continual verification of the working profile/window/page. Agents never
take the user's foreground focus: all work runs in unselected background tabs,
and a hidden page that will not render or respond gets Chromium focus emulation
on that page instead of a tab or window activation. A required step that still
cannot be done in the background goes to the user by name while other work
continues.

The entry file leads with these critical rules. Profile/focus mechanics,
lifecycle/recovery, and tool/data procedures are separate bundled references
read when the operation needs them.

### `chatgpt-web`

Use when the user explicitly wants the ChatGPT web provider, BrowserOS neo-backed
capabilities, or local attachments. The skill writes each submission from the
matching family in `references/consultation-templates.md` (PR review, after
fixes, plan check, planning where Pro writes the plan, on-track check, design
round, diagnosis, audit, retry, new thread) in the user's voice, with the
canonical sources attached whole and no verdict token, answer cap, scope
fence, or commit SHA; `prompt-authoring` discipline holds underneath. The
agent watches for Pro's answer rather than handing the wait to the user. It
requires reading and applying the `browseros` skill, verifies that the bound
BrowserOS neo profile is already logged in, and uses one eligible tab without silently inheriting
its arbitrary conversation.
Use the most applicable project. Prefer a matching recent Pro thread for the
same workstream; assess whether a longer thread needs a fresh conversation with
the necessary context carried over. An explicit exact-thread or new-chat
request wins. Independent asks remain serial. The default is GPT-6 Astra Pro
with Extended thinking when mode or effort is omitted. The skill is prose-only:
no scripts, runners, harnesses, API calls, or automated login.
Pro means GPT-6 Astra's literal `Pro` option, never Extra High, xhigh, Ultra,
Thinking, or the highest remaining setting. Pro is the top `Power` position of
the `Latest` model (the composer pill then reads `6 Pro`); it is not an entry
in the model list. If `Power` cannot reach Pro in the `Chat` picker, it
probably means a temporary account rate limit. The skill
uses `$browseros` to bind only the consultation profiles,
the BrowserOS neo profiles labeled `Pro 1` through `Pro5` or whichever are
configured. Those labels are browser profile names, not the model: the agent
selects `Pro` in the model picker, reads it back from the page before every
Send, and reports that reading as the model. Never use the user's
`Work` profile, including for retries or old-thread continuation; preserve its
rate-limit capacity. Note which account currently offers Pro, which are
unavailable, and when checked; use the working account and refresh stale notes
on resume. There is no fixed account count or rotation order. All should have
the same projects; continually verify the profile/window/page and carry the
conversation context into the same-named project after switching.
For a Pro rate limit, only after the consultation profiles' accounts are exhausted does it
pause the blocked Pro consultation while independent authorized work continues; no substitute
reviewer can satisfy a required Pro review. Inside ChatGPT it
always uses the `Chat` surface, never `Work`: Pro exists only in `Chat`, and
Work's reasoning slider does not select GPT-6 Astra Pro in Chat.

Data questions require an attached `@BigQuery` connector; GitHub or repository
questions require `@GitHub`, and questions needing both require both. The agent
must verify actual retrieval of the required data or code. If a required
connector is unavailable or fails, switch to another suitable consultation profile or
stop and tell the user. A confident answer based on guessed data or inaccessible
code is invalid and cannot count as a completed consultation or review.

The main skill puts these critical rules first and loads account/conversation,
composer/attachment, and generation-observation details from bundled references.
Pro regularly takes around 30 minutes and can take longer; this is not a
deadline. Check actual thinking/activity and answer content every 3–5 minutes,
including the current response's Activity panel outside `main`. After at least
15 minutes without substantive progress, reload once and inspect the recovered
state. Recover autonomously through a verified full-request retry or, if needed,
a branch. Do not click Stop answering unless the user asks, or replace the
expert's question with a demand to finish immediately.

### `skill-authoring`

Use when a skill package needs to be created, restructured, re-scoped against sibling skills, slimmed, or validated: its trigger description, entry file, references, scripts and metadata, and whether it loads when it should and reaches the agent whole.

It explains how runtimes pick and load skills rather than listing rules, and
hands what the skill teaches to `prompt-authoring` (prose) and
`intuition-building` (judgment).

### `intuition-building`

Use when an agent is asked to teach or build an intuition, or is turning a request, correction, review finding, failed test or lesson into a skill, prompt, instruction file, memory or worker brief. It teaches what an intuition is, how to build one, what it is not, and when a plain rule is the right tool, through like-this and not-like-that examples. It is prompt-only; `skill-authoring` still owns packaging and `prompt-authoring` owns prompt structure.

### `herdr-helper`

Use when the user wants a higher-level Herdr operation that composes several
session, workspace, pane, and agent steps. Its first workflow migrates a
workspace between sessions by reconstructing the destination without stealing
focus, attaching the exact resumable agent conversation when available,
verifying both sides, and obtaining fresh confirmation before closing the
source. Use `$herdr` directly for ordinary navigation, splitting, renaming, or
same-session pane movement.

### `save-point`

Use when the user wants everything saved, stopped, or brought back: before restarting or shutting down the computer, when stopping all agents for a while, or when restoring afterwards. `scripts/savepoint.py save` records every Herdr pane and its agent's live resume id from the agent's own records (Claude Code's `sessions/<pid>.json`, Codex's open rollout file) in about two seconds; `stop` exits the agents in parallel and leaves alone any pane with typed text in its input box; `resume` brings them back a few at a time with live work first and puts unsent drafts back; `tmp-save` and `tmp-restore` clone `/tmp` across a restart. The skill teaches the judgment around the script: drafts belong to whoever typed them, remote sessions tied to an ssh connection die with it, what a stop takes with it and the note that brings it back. Use `$herdr-helper` to move one workspace between Herdr sessions and `$agent-watcher` to move one stalled session to an account with room.

### `figma-best-practices`

Use when the user wants to create, audit, or repair a Figma file, component library, variable/token system, prototype, Dev Mode surface, Code Connect mapping, Make kit, Sites page, Buzz template, Slides deck, or MCP-readable design artifact. The skill is prompt-only: it applies bundled Figma file-craft doctrine so the file is structurally honest, tokenized, componentized, semantically named, and ready for downstream human, developer, publishing, and AI consumers. Use implementation or Figma automation skills instead when the task is building code from a Figma design or operating the Figma UI itself.

### `fal-ai-tools`

Use when the user wants to use fal.ai tools, models, MCP, SDK/API calls, background removal, media generation or editing, model discovery, schema lookup, pricing checks, file upload, inference, polling, or result receipts. The skill is prompt-first: it prefers visible fal MCP tools, falls back to `fal_client` or raw HTTP when MCP is unavailable, checks live schemas and pricing before paid calls, and keeps fal keys redacted. Use provider-specific implementation or frontend skills instead when the task does not call fal.

### `transcribe-audio`

Use when the user wants a local recording transcribed to a saved plain-text
file with OpenAI. The skill discovers the newest eligible transcription model
from current official sources, follows that model's supported API even when it
is realtime-only, protects the API key, chunks long recordings, preserves
timeline order under parallel execution, and verifies the completed text file.
It does not own speech generation, audio editing, summary-only work, timed
subtitles, or live microphone captioning.

### `flutter-reference`

Use when the user wants Flutter-specific guidance for building, reviewing, repairing, or diagnosing mobile apps or games. The skill is doctrine-only: it collects grouped Flutter references for architecture, Dart style, state management, lifecycle, performance, rendering, memory, testing, CI, accessibility, localization, security, platform integration, assets, input, and Flame/game-loop guidance. Use current official docs first when the request depends on latest Flutter, Dart, Android, iOS, or package behavior.

### `eli10`

This package is retained in the repository for manual use but is not installed by `make install` or `make remote_install`. Normal Codex, Claude Code, and Gemini sessions therefore do not discover it from the arch_skill installed surface.

### `eline`

This package is retained in the repository for manual use but is not installed by `make install` or `make remote_install`. When used, it pitches an explanation, summary, status, decision, or rewrite at a competent engineer who is new to the system and short on time: the ELINE (Explain Like I'm a New Engineer) style. It assumes college-level CS and common industry vocabulary, glosses only system-specific names by their engineering role, collapses off-path components to their interface, and layers depth as thesis, setup, and problem area with critical evidence. It adds exact identifiers only when the reader will act on them and otherwise closes with the questions the reader would ask next. It is a response style, not the task owner.

### `pr-authoring`

Use when the user wants a high-quality GitHub pull request written and published from real repo changes. The skill inspects repo truth, uses its vendored PR scaffold as a quality reference, creates or updates the GitHub PR, and returns the PR link instead of only printing suggested text.

### `pr-review-followthrough`

Use when the user explicitly wants an already-open GitHub pull request followed through until merge-ready. The skill polls live PR state, handles actionable review comments and checks, replies on the exact thread or comment surface, pushes accepted fixes to the same branch, and stops before merging.

### `commit-history-authoring`

Use when the user wants the current branch's commit messages rewritten into an informative history from the point where the branch diverged from its nearest parent branch. The skill inspects the inferred branch-span range, diffs, old messages, trailers, and any evidenced active arch plan; it then applies a message-only rewrite with a backup branch while preserving commit boundaries, patch content, author metadata, and final tree state. It allows commits already reachable from the current branch's own remote-tracking ref, but refuses dirty worktrees, unrelated shared remote refs, current-branch remotes ahead of local `HEAD`, protected branches by default, and merge commits. It never pushes or force-pushes.

### `amir-publish`

Use when Amir wants to publish this skills repo across his usual machines: commit and push the current local work, install locally, then SSH to the fixed host list, skip the current host, pull the same branch from the same directory, and install remotely.

### `codex-cleanup`

Use when `~/.codex` is multi-GB, old session JSONL/log/cache files are bloated, or many parallel Codex instances are stalling on SQLite `database is locked`. The skill ships a local bash helper that defaults to dry-run, refuses to run `--apply` while any `codex` process is alive, prunes stale dated/cache/temp files, checkpoints SQLite WALs, and rotates `log/codex-tui.log` without touching live config, credentials, memories, plugins, skills, prompts, or history indexes.

### `disk-cleanup`

Moved to devcluster: [skills/disk-cleanup](https://github.com/aelaguiz/devcluster/tree/main/skills/disk-cleanup) is the one cleanup skill for every machine, and devcluster runs it each night with each machine's notes and keep list ([devcluster#28](https://github.com/aelaguiz/devcluster/issues/28)). `mac-studio-disk-cleanup` and `home-disk-cleanup` are gone; their machine maps are notes in the cluster config.

### `codex-babysit`

This package is retained in the repository for manual use but is not installed by `make install` or `make remote_install`. When used manually, it keeps an already-running Codex goal-mode tmux pane alive across real usage limits or process death, rotates `aim` accounts only when Codex is actually blocked, restarts, resumes the same session, and verifies work resumed.

### `fresh-consult`

When explicitly selected, use when the user or another skill wants a clean, independent read-only second
opinion on a concrete artifact, completion claim, flow-consistency question, or
readability check. Ordinary same-host work uses a new clean native child
(`fork_turns: "none"` in Codex or a clean named/custom subagent in Claude).
Cross-provider, unavailable exact-model/profile, lifecycle, isolation,
automation, or structured-receipt needs use the external CLI lane. Reviewers
do not edit or create children; the parent checks workspace state and
integrates the verdict.

For an external consult, the user supplies enough information to resolve the
runtime, model/profile, and effort, or the skill asks once. Codex aliases remain
exact (`astra`, `luna`, `terra`), and an omitted external Codex model defaults to
`gpt-6.2-sol`; an omitted effort on that Sol lane defaults to `xhigh`. Bare
Kimi defaults to `kimi-code/k3` at `max`; natural Grok requests use `grok-4.6`
and still require an explicit effort. Bare Gemini or Carbon defaults to
`gemini-4-carbon` at `high` (explicit Argon selects `gemini-4-argon` at `high`). Exact model versions and profiles are
preserved without silent downgrade or provider switch.

The first request in a consult line starts clean and preserves the exact native
child handle or external session id. The second and third same-line requests
resume that exact reviewer by default. The fourth starts a new clean reviewer
unless the user explicitly asks to continue. A new independent gate, changed
runtime/model/effort, or changed work root also starts clean; the skill never
resumes a merely "latest" session.

External chains keep `chain.json` plus per-turn prompt, final, event, stderr,
execution, session-id, and resume receipts under `/tmp/fresh-consult/...`.
Native runs preserve the host child handle and return contract. Long reviews
are monitored patiently without tight polling.

Use `fresh-consult` for clean read-only opinions and exact-reviewer follow-ups.
Use `agent-delegate` only when an editful **external** worker/session is the
deliberate lane; dispatch ordinary same-host editful work natively. Use
`codex-review-yolo` for the exact external `-p yolo` profile/receipt pattern,
and `stepwise` or `arch-epic` for ordered role lifecycles.

### `delegated-implementation`

Use this execution contract when a coordinator runs `issue-to-pr`,
`epic-to-prs`, or `milestone-to-pr`, or the user asks the parent to keep requirements and review while
workers implement accepted work. Astra uses GPT-6.2 Sol at high; Fable uses
Opus 5; any other parent uses a native child on its own model. The active
harness supplies agent mechanics. Workers implement, test, and repair code; the
parent personally reviews every deliverable and changed code line, including
later fixes. All skill authorship stays with the parent using `skill-authoring`;
workers may run validation.
The calling workflow keeps its Pro cadence, delivery obligations, and completion
boundary. This helper does not invoke conductor's full workflow.

### `agent-delegate`

Use when an editful external worker/session provides a concrete benefit: a
different provider, a load-bearing exact model/profile, durable exact-session
continuation, process isolation, automation, or structured receipts. These are
recognition examples, not an allowlist or approval gate. Ordinary same-host
implementation, investigation, and repair use the host's native children
directly. The adapter preserves exact model resolution, hook-suppressed CLI
invocation, namespaced receipts, shared-worktree reporting, and exact-handle
resume.

Fresh-resumable is the default. When the caller explicitly requests parallel workers, `agent-delegate` creates a group directory and launches ordinary fresh-resumable child workers, then inspects repo state before reporting the combined result. Stateless one-shot is available only when explicitly requested and the selected CLI can honor it; Kimi always persists a session, even when its receipt is ignored. Explicit resume uses a same-runtime session id or prior run directory. Claude and Kimi resume use `-r <session_id>` from the original work root; Codex resume uses `codex exec resume <thread_id>` and never `--last`; Cursor Agent and Grok resume use `--resume <session_id>` and never latest-session selection; agy resume uses `--conversation <conversation_id>` and never `--continue`. The skill does not resume "latest" sessions, cross runtimes, or use external continuation controllers as a strategy.

The user supplies enough information to resolve runtime, model/profile, and effort, or the skill asks once before invoking. A Codex lane accepts `sol`, `astra`, `luna`, and `terra` as the exact `gpt-6.2-sol`, `gpt-6.2-astra`, `gpt-6-luna`, and `gpt-6.1-terra` choices; an omitted Codex model defaults to `gpt-6.2-sol`, and an omitted effort on that Sol lane defaults to `xhigh`. Runtime can be inferred from unambiguous model families such as `Luna`, `Terra`, `GPT6SOLXI`, `fugu`, or `fugu-ultra` for Codex, `Claude Fable 5.1` for Claude, `Cursor Agent composer 2.5` for Cursor Agent, `Grok Build` for Grok, `Kimi K3` for Kimi Code, or `Gemini`, `Carbon`, or `Argon` for the Antigravity CLI. Cursor Agent Composer resolves to `composer-2.5-fast`; natural Grok requests resolve to `grok-4.6`; bare Kimi resolves to `kimi-code/k3` at `max`; bare Gemini or Carbon resolves to `gemini-4-carbon` at `high` (explicit Argon resolves to `gemini-4-argon` at `high`), the highest of its `low`, `medium`, and `high` levels. K3 advertises `low`, `high`, and `max`; an explicit `medium` or `xhigh` is preserved as a forced override. Exact model versions and profile names are preserved; there is no silent downgrade, provider switch, effort substitution, detached fallback, separate-worktree fallback, or ambiguous resume fallback.

Delegated children commonly take 5+ minutes; broad edits, verification, `xhigh`, `max`, or `ultra` can reasonably take 20-40 minutes. Poll live streams every few minutes, not every few seconds.

Use `agent-delegate` for deliberate external editful delegation,
fresh-resumable by default and resumed only by exact handle. Keep parallel
external fanout proportionate to independent scope, current host state, and
the parent's integration capacity. Use `fresh-consult` for read-only opinions,
`plan-implement` for ordinary native plan-backed work, `model-consensus` for
two-participant convergence, and `stepwise` or `arch-epic` for ordered role
lifecycles.

### `plan-audit`

When explicitly selected, use when the user wants an existing planning artifact audited before work starts, in whatever format it already uses: PRD, migration plan, architecture plan, checklist, issue body, inline plan, or design doc. It improves plan quality by checking the North Star, done-state requirements, real ambiguity, constraints and non-constraints, repo/code truth when relevant, depth-first implementation risk, tiny-team simplicity, existing-pattern fit, drift-proofing, side doors, required deletes, and proof gaps.

Use `plan-audit implementation-audit` when the user wants code already written for a plan reviewed against that plan. This mode reviews code shape, owner path, SSOT, side-door closure, duplicate truth, stale docs/prompts, proof gaps, drift, caller fit, changed tests as code, and elegance. It is not generic diff review, does not run tests or CI, does not ask for logs, and does not investigate whether a completion claim is truthful.

The skill is prompt-first and doctrine-only. It may maintain `<PLAN_STEM>_PLAN_AUDIT.md` beside file-backed plans for repeat audits, but it does not write the plan, implement it, choose workflows, or add deterministic scripts, runners, controllers, scorers, or harnesses.

### `plan-implement`

When explicitly selected, use when the user wants to implement an existing plan, phase, section, checklist, issue-body plan, or design doc while keeping implementation state easy to resume. The skill works depth-first from narrow proven slices, keeps `<PLAN_STEM>_IMPLEMENTATION_LOG.md` beside non-trivial file-backed plans, reuses proof until a real invalidator makes it stale, runs checks for impact rather than habit, and uses plan-audit implementation lenses for warm review while code is still easy to repair.

The plan remains source of truth, the plan-audit log owns `PLA-*` and `IMP-*`
findings, and the implementation log is speed/resume state. Independent native
children start clean, accepted repairs return to the exact implementer, and
independent rechecks use new clean critics. The parent owns scope, integration,
and proof. An explicitly requested external worker or conductor remains a
deliberate route under the shared policy.

Use `plan-implement` when the parent implements with optional native children.
Use `conductor` when the parent should remain a non-implementing architect
and reviewer while delegated workers drive the plan or outcome.

### `conductor`

When explicitly selected, use when the user wants a goal conducted to verified completion by delegated
workers while the parent remains the executive architect, scope judge, and
deeply cynical reviewer. Intake spans a spectrum: a finished plan document, a
partial plan, or a described outcome. Outcome and partial-plan intake first
run an executive shaping stage — parallel research workers propose as
evidence, the parent trims to the smallest sufficient solution and writes an
outcome map with observable done-ness and non-goals, and one user scope
approval signs off the boundary. The parent extracts an execution map into
`<PLAN_STEM>_CONDUCTOR_LOG.md` and stops before dispatch if the conducted
artifact has no observable done-state or defensible approved scope; the
readiness gate is never waived.

Execution resolves a worker profile before a lane. The fleet default is
Codex `gpt-6.2-sol` at `xhigh`, with one-word swaps to Kimi (`kimi-code/k3`
at `max`), Carbon (`gemini-4-carbon` at `high`), Argon (`gemini-4-argon` at `high`), Grok (`grok-4.6`), Cursor (`composer-2.5-fast`), or Claude, and it
covers every heavy role — implementation, research, verification, any
requested cynical review, and the cold verifier. That profile runs on a native
child when the host can reach the model in its child catalog, pin both the
model and the thinking level, and hold the pin across send-back resumes;
otherwise it runs as a fresh-resumable `$agent-delegate` session, and the log
says which test failed. Cross-provider reach, `aim` usage-limit rotation,
sessions outliving the parent, required receipts, and concurrency past the
native cap are the recognized external reasons. An unpinned native child runs
the parent's expensive model and never carries bulk reading. Codex usage
limits rotate via `aim` with exact-session resume, so a rate-limited worker
continues instead of being replaced. Accepted findings return to the exact
worker through its original transport; independent reviewers and the cold
verifier start clean on the fleet profile. The parent audits
every claim against code, delegates proof, records checkpoints, and closes
only on plan-required proof plus the final whole-plan gate. That gate is the
conductor's own sweep plus the cold verifier: `cynical-code-review`,
`cynical-architecture-review`, and `cynical-cruft-removal` are advisory and
run only when the user asks for them, so the conductor offers them on a large
or structural change set instead of running them unasked.

The parent never edits source code during the conductor stage or accepts worker
self-reports as truth. When the user wants the finished work published,
delivery is delegated too: a dedicated worker — never the parent — runs
`$pr-authoring` and `$pr-review-followthrough` until CI is green and the PR is
merge-ready, the parent verifies the published PR first-hand, and the user
gets a standard at-a-glance delivery report (PR, CI, accomplished, tested,
reviewed, issues) at publication and again at merge-ready.

`$conductor terra` remains the explicit external delivery shortcut. Its
dedicated worktree, Codex `gpt-6.1-terra` at `xhigh`, three new clean external
reviews, repair/re-review loop, PR publication, and PR follow-through are the
point of that lane. Merely naming Terra in an ordinary conductor request does
not activate it.

Use `conductor` for plan-or-outcome worker execution with parent review. Use
`plan-implement` when the parent should implement the plan itself. Use
`agent-delegate` for one concrete **external** delegated task, and `plan-audit`
to audit a plan rather than implement it.

### `model-consensus`

When explicitly selected, use when the user wants two selected model participants to cross-check,
critique, and converge on a plan, architecture, investigation, design, or
concept. The parent resolves transport separately: same-host roles use
separate new clean native children when the host can honor the requested
capability; cross-provider or unavailable exact-model/profile roles use
external resumable sessions. Every round resumes each exact participant, and
parent relay remains the default topology. No deterministic runner,
controller, or harness is added.

For investigations, root-cause work, and "read everything" cross-checks, the parent preserves discovery freedom. It records the raw user goal, exact user-named artifacts, desired output, and hard constraints. The child models choose and cite the code, docs, research, tests, commands, and local evidence they need.

For architecture or implementation-plan work, the skill keeps the existing single-path pressure: both models inspect canonical owners, adjacent patterns, duplicate pathways, and proof surfaces before agreeing on where the work should live.

The user names the two participant identities. Native roles use only model
capabilities the active host can confirm; an unavailable load-bearing exact
identity selects the external lane. External shorthand follows the shared
model resolver, preserves exact versions/profiles, and defaults an omitted
external Codex model to `gpt-6.2-sol` and its omitted Sol effort to `xhigh`.
Bare Kimi selects `kimi-code/k3` at `max`; natural Grok wording selects
`grok-4.6` and keeps the explicit-effort requirement. Bare Gemini or Carbon
selects `gemini-4-carbon` at `high` (explicit Argon selects `gemini-4-argon` at `high`).

External participants preserve event/final receipts; native participants
preserve exact host child handles. Both remain read-only, and the parent checks
workspace state before synthesis.

Use `model-consensus` for collaborative or adversarial convergence and
`fresh-consult` for one read-only opinion. Use `agent-delegate` only for an
explicitly external editful worker/session; ordinary same-host work uses native
children directly. Use `stepwise` or `arch-epic` for ordered implementation.

### `contact-sheet-builder`

Use when the user wants a quick local contact sheet from existing image files, folders, globs, or attached local image paths. The skill uses one Pillow renderer script and defaults to dense labeled PNG sheets, dynamic near-native edge-to-edge canvas sizing, `0px` outside margin, `2px` gutters, Preview opening on macOS, overwrite protection, and concise receipts. Use `--margin` and `--gutter` only when spacing needs to change. Use `--no-open` for headless or batch runs. Use `--page-width` and `--page-height` only when a fixed page-style overview is wanted. Invoke the script directly with the `python3` that has Pillow installed. It is not for generating or editing images, video frame extraction, Figma boards, slide/doc layouts, provider APIs, or theme-specific generation flows.

### `decision-deck`

Use when an agent needs a person's approval or choice on something they must see to judge, or has several decisions waiting at once. The skill writes one JSON spec per round and serves it with the bundled `scripts/decision_deck.py` (standard library only) as one interactive HTML deck: one decision per slide, the question as the title, the exact thing being decided as the evidence (pictures, a redline of a text change, a chart, a table, or a video clip the person plays on the slide), the recommendation first, and the options as one-click buttons with a comment box. Each click and comment lands at once in an append-only JSONL ledger; the agent watches it, acts on each answer as it lands, and writes what it did back onto the slide with `act` and `reply`. `asks` prints a plain-text copy of every ask for the chat message, so the person can answer from a phone or from chat. Before serving, `scripts/decision_deck_check.py` renders every slide at desktop and phone width through Python Playwright and Chromium and reports anything clipped or unreadable, and `text` gives a fresh reader the deck's words to read cold. The server binds loopback unless given a private-network address. It is not for a single quick question that fits in a chat message, for presenting findings as slides (`deck-authoring`), or for card or inbox approval systems.

### `fc-branded-pdf`

Use when the user wants Markdown, a memo, a report, exported document content, pasted notes, or a small packet turned into a local FC / Poker Skill branded PDF. The skill keeps a Markdown source file, renders it with the bundled `scripts/render_markdown_to_pdf.sh` helper, and verifies page count, extracted text, and visual preview when layout matters. It is local-file only: it does not upload to Drive, archive to Drive, or manage Drive folders. It requires `pandoc` plus Chrome or Chromium on the host.

### `cf-share`

Use when the user wants a local artifact — an HTML report, screenshot set, analysis bundle, PDF, or any static files — shared with the team by link. The skill uploads through the bundled `scripts/cf_share.sh` helper to the dedicated `fc-share` Cloudflare R2 bucket and returns a public unguessable `https://share.fun.country/<slug>/...` URL. Before returning the link, ordinary public GETs check HTTP 200, no-store headers, and matching bytes for every uploaded page and asset.

When the user requests a stable URL, reuse its slug and entry path. The helper purges only the current upload's CDN URLs, versions changed preview images, and adds content versions to static media/document embeds to prevent reuse of old browser playback buffers. Headline and direct download URLs stay stable. Stable republishes require Zone: Cache Purge on the public domain's zone.

Shares are unlisted but public: anyone with the URL can view them, so sensitive material stays off this lane. The secret env file at `~/.config/cf-share/env` holds the Cloudflare credentials; token scopes, file format, and setup live in the skill's `references/setup.md`. It is not for product content (`ps-content` CDN), app deployments, or claude.ai Artifacts.

### `youtube-channel`

Use when an agent should do something on Poker Skill's YouTube channel without the browser: upload a video unlisted for review, schedule or publish it on the owner's yes, change titles, descriptions, tags, privacy, languages, captions or playlists, read and answer comments, edit the channel page, or pull the channel's numbers. The bundled `scripts/yt.py` (standard library only) refreshes the channel's OAuth grant, runs YouTube's resumable upload, reads before every edit so an update changes only the fields asked for, and prints short summaries with `--json-out` for full responses; `raw` reaches any other method. The grant lives in the secrets repo; `references/setup.md` covers signing in again and other machines. It is not for YouTube ads, making the video itself, or what only YouTube Studio does (title and thumbnail A/B tests, dubs, end screens, cards, community posts).

### `cynical-code-review`

When explicitly selected, use when the user wants a prompt-only skeptical implementation-integrity code review over implemented code, a branch, diff, path set, completion claim, or optional plan-backed implementation and wants the review saved to disk. The skill assumes the completion story may be misleading, treats names/docs/status/tests as claims rather than proof, hunts name-only completion, split-brain owners, side doors, partial unification, stale authority paths, stopped-short user workflows, overbuilt machinery, scope contamination, fake proof receipts, and docs/status/tests that mask broken code, then writes `target.md`, `suspicion-map.md`, `coverage.md`, `findings.md`, and `verdict.md` under `/tmp/cynical-code-review/...`. Its verdicts are `approve`, `not-approved`, or `coverage-incomplete`.

It is review-only and workflow-neutral. It does not fix code, run a runner, dictate the user's next workflow, invoke external review/delegation skills, manually spawn `codex`, `claude`, `agent`, `grok`, `kimi`, or `agy` subprocesses, or turn review into a test/doc nit pass.

Use `cynical-code-review` when distrust of the implementation story is the job. Use `exhaustive-code-review` when coverage is the deliverable, `plan-audit implementation-audit` when plan fit is the main question, `codex-review-yolo` for an explicit Codex `-p yolo` fresh-eyes review, and `thermo-nuclear-code-quality-review` for maintainability-only review.

### `cynical-architecture-review`

When explicitly selected, use when the user wants a prompt-only skeptical architecture review over a branch, diff, subsystem, plan-backed implementation, or code area and wants the review saved to disk. The skill assumes the architecture may have emerged accidentally through iteration, preserves the intended UX and hard experiment requirements, hunts sprawl, invalid split ownership, duplicate truth, accidental abstractions, compatibility shims, flags-as-architecture, registries, adapters, state spread, wrong decomposition, and needless complexity, then writes `target.md`, `architecture-map.md`, `complexity-ledger.md`, `subtraction-map.md`, `coverage.md`, `findings.md`, and `verdict.md` under `/tmp/cynical-architecture-review/...`. Its verdicts are `approve`, `not-approved`, or `scope-incomplete`.

It is review-only and workflow-neutral. It does not fix code, run a runner, dictate the user's next workflow, invoke external review/delegation skills, manually spawn `codex`, `claude`, `agent`, `grok`, `kimi`, or `agy` subprocesses, redesign the product, or turn review into a QA/test/doc pass unless the user explicitly asks.

Use `cynical-architecture-review` when accidental architecture and subtraction are the job. Use `cynical-code-review` when distrust of the implementation story is the job, `exhaustive-code-review` when coverage is the deliverable, `plan-audit implementation-audit` when plan fit is the main question, and `thermo-nuclear-code-quality-review` for maintainability-only review.

### `cynical-cruft-removal`

When explicitly selected, use when the user wants a prompt-only skeptical cleanup review over a repo, branch, diff, subsystem, test suite, dependency set, generated artifact set, or docs/examples/prompt surface and wants a deep deletion report saved to disk. The skill assumes references are not proof of value, identifies live roots and current purpose, hunts dead code, self-referential islands, retired V1/V2 paths, stale feature flags, worthless tests, fake coverage, unused dependencies, obsolete configs/scripts, stale generated artifacts, point-in-time docs/examples, and other low-value artifacts, then writes `target.md`, `live-root-map.md`, `purpose-map.md`, `reference-graph-notes.md`, `low-value-catalog.md`, `test-bloat-report.md`, `deletion-candidates.md`, `keep-decisions.md`, `coverage.md`, `findings.md`, and `verdict.md` under `/tmp/cynical-cruft-removal/...`. Its verdicts are `cruft-found`, `no-material-cruft-found`, `scope-incomplete`, or `unsafe-to-judge`.

It is review-only and workflow-neutral. It does not fix code, delete files, run a runner, dictate the user's next workflow, invoke external review/delegation skills, manually spawn `codex`, `claude`, `agent`, `grok`, `kimi`, or `agy` subprocesses, or turn review into a QA/test/doc pass.

Use `cynical-cruft-removal` when deletion value and low-value artifact discovery are the job. Use `cynical-code-review` when distrust of the implementation story is the job, `cynical-architecture-review` when accidental architecture and subtraction are the job, `arch-docs` for docs-only cleanup, `exhaustive-code-review` when coverage is the deliverable, and `thermo-nuclear-code-quality-review` for maintainability-only review.

### `exhaustive-code-review`

When explicitly selected, use when the user wants a prompt-only exhaustive code review over a branch,
diff, path set, plan scope, or completion claim and wants the review saved to
disk. The skill applies every slice of its bundled review catalog whose inputs
are present in the target and records a final state for each applied check. When
the user names a worker type or count ("use 12 sonnet agents"), it deals the
slices across that many new clean native read-only children of exactly that
type, bounds fanout by host slots, collision risk, and parent integration
capacity, verifies every reported finding in the parent, and accounts for every
return before writing `target.md`,
`coverage.md`, `findings.md`, and `verdict.md` under
`/tmp/exhaustive-code-review/...`. Its verdicts are `approve`, `not-approved`,
or `coverage-incomplete`.

It is review-only and workflow-neutral. It does not fix code, run a runner, dictate the user's next workflow, invoke external review/delegation skills, or manually spawn `codex`, `claude`, `agent`, `grok`, `kimi`, or `agy` subprocesses.

Use `exhaustive-code-review` when coverage is the deliverable. Use `cynical-code-review` when distrust of the implementation story is the main question, `plan-audit implementation-audit` for plan-backed code review, `codex-review-yolo` for an explicit Codex `-p yolo` fresh-eyes review, and `thermo-nuclear-code-quality-review` for maintainability-only review.

### `thermo-nuclear-code-quality-review`

Use when the user explicitly asks for a thermo-nuclear / thermonuclear review, a code-judo review, an especially harsh maintainability review, or a strict audit of structural quality, file sprawl, spaghetti branching, abstraction boundaries, and codebase health. This is a vendored Cursor Team Kit skill installed from `vendor/cursor/plugins/cursor-team-kit/skills/thermo-nuclear-code-quality-review/`.

It is a rubric-only review skill. It has no local runner, no Stop-hook controller, and no subprocess requirement. The installer copies the skill package only; it does not install Cursor Team Kit's Cursor-specific agents or rules.

Examples:

- `Use $thermo-nuclear-code-quality-review on this diff`
- `Run a thermonuclear maintainability review`
- `Use the code-judo quality rubric on this PR`

Practical rule:

- Use `thermo-nuclear-code-quality-review` only when the user wants this unusually strict maintainability rubric.
- Handle ordinary code review requests with the host agent's normal review response unless the user names a specific review skill.
- Use `fresh-consult` for broader fresh-eyes second opinions. Use
  `codex-review-yolo` only when the user wants the explicit Codex `-p yolo`
  profile or its external receipt contract.

## Usage

- Invoke a selected workflow as `$skill-name`; see [Shipped skills](#shipped-skills) for the available choices.
- Full-arch execution defaults to `miniarch-step` when the trimmed command surface is enough and `arch-step` when the broader or helper-heavy surface is needed.
- Choose `arch-docs` explicitly for its documentation-retirement loop.
- Read-only checklist and next-step inspection uses `arch-flow`.

Examples:

- `Use $arch-step "do the full arch flow for this change"`
- `Use $arch-step new "build this"`
- `Use $arch-step advance docs/MY_PLAN.md`
- `Use $arch-step advance docs/MY_PLAN.md RUN=1`
- `Use $arch-step auto-plan`
- `Use $arch-step consistency-pass docs/MY_PLAN.md`
- `Use $arch-step implement-loop docs/MY_PLAN.md`
- `Use $arch-step auto-implement docs/MY_PLAN.md`
- `Use $arch-step full-auto docs/MY_PLAN.md`
- `Use $arch-step-goal-prompt to write a Markdown goal prompt for $arch-step auto-plan docs/MY_PLAN.md`
- `Use $arch-step-goal-prompt to strengthen this auto-implement goal with strict reviewers`
- `Use $miniarch-step for this feature`
- `Use $miniarch-step auto-plan`
- `Use $miniarch-step implement-loop docs/MY_PLAN.md`
- `Use $miniarch-step auto-implement docs/MY_PLAN.md`
- `Use $miniarch-step full-auto docs/MY_PLAN.md`
- `Use $arch-epic to break this migration into sub-plans and run them in order`
- `Use $arch-epic auto-plan docs/EPIC_AUTH_MIGRATION_2026-06-07.md`
- `Use $arch-epic auto-implement docs/EPIC_AUTH_MIGRATION_2026-06-07.md`
- `Use $arch-epic to automatically implement this approved epic end to end`
- `Use $arch-docs`
- `Use $arch-docs auto`
- `Use $arch-mini-plan docs/MY_PLAN.md`
- `Use $lilarch for this small feature`
- `Use $bugs-flow on this Sentry issue`
- `Use $bottom-up-diagnostic to rebuild this funnel rate user by user before trusting the aggregate`
- `Use $audit-loop`
- `Use $audit-loop review`
- `Use $audit-loop auto`
- `Use $comment-loop`
- `Use $comment-loop review`
- `Use $comment-loop auto`
- `Use $audit-loop-sim`
- `Use $audit-loop-sim review`
- `Use $audit-loop-sim auto`
- `Use $north-star-investigation for this quantified performance hunt`
- `Use $arch-flow docs/MY_PLAN.md`
- `Use $arch-skills-guide for this request`
- `Use $agent-definition-auditor to audit this AGENTS.md`
- `Use $agents-md-authoring to tighten this AGENTS.md`
- `Use $prompt-authoring to refactor this prompt`
- `Use $browseros before updating this record in the already-open authenticated web app`
- `Use $chatgpt-web to ask ChatGPT for a Pro Extended second opinion on this plan`
- `Use $skill-authoring to audit this skill package`
- `Use $figma-best-practices to audit this Figma library for Dev Mode and MCP readiness`
- `Use $fal-ai-tools to remove the background from this image with fal.ai`
- `Use $transcribe-audio to transcribe the M4A in Downloads with the latest OpenAI transcription model`
- `Use $flutter-reference to review this Flutter app architecture`
- `Use $pr-authoring to write and publish a PR for this branch`
- `Use $pr-review-followthrough on PR #1234`
- `Use $commit-history-authoring to rewrite this branch's WIP commits into informative branch history`
- `Use $amir-publish`
- `Use $cynical-code-review to audit this implemented plan and assume we missed the point`
- `Use $cynical-architecture-review to find accidental architecture and simplify it without changing the UX`
- `Use $cynical-cruft-removal to find low-value code, tests, docs, configs, and generated artifacts that should go away`
- `Use $overbuild-audit on this plan: where are we overbuilding?`
- `Is this PR overbuilt relative to what I asked for? What do we rip out?`
- `Use $exhaustive-code-review on this full branch`
- `Use $thermo-nuclear-code-quality-review on this diff`

### Codex model preference

Default Codex to `gpt-6.2-sol` at `xhigh`. Bare `sol` selects GPT-6.2 Sol. Preserve explicit model versions and effort choices, including older Sol versions and Astra. The shared orchestration policy owns this preference; the deterministic resolver fills omitted choices without redirecting explicit selections.
