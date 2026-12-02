# Overbuild Types And Grounded Cases

Read this before your first audit in a session and whenever a piece is borderline. The families and types match `SKILL.md`. Each type gives what it looks like, the diagnostic questions that catch it, grounded cases (what was built or planned, why it failed, and the simple version), and turning edges where cutting would be wrong.

The cases teach pattern recognition; they are not a lookup table. A piece can be overbuilt in a way no case here shows, and a piece that resembles a case here can be exactly what the user asked for. The ask decides.

## Table of contents

- A. Scope: unrequested scope, speculative generality, outside the task, invented rules
- B. Size and shape: heavier than the job, new layers, flags and modes, guards and gates, extra state, retry and repair, heuristic instead of signal, code where judgment belongs, reinventing
- C. Old stuff kept alive: dual paths and shims, second owner, dead code kept, debug residue
- D. Hiding failure: fallbacks, guessed fixes and hacks
- E. Proof and tests: test sprawl, proof ceremony
- F. Process and prose: process overhead, doc and prompt bloat, caution and authority plumbing
- How to recognize an overbuild ask and apply the bar

---

## A. Scope: what got built

### A1. Unrequested scope

**Looks like:** features, screens, settings, modes, operator surfaces, CLIs, scripts, integrations, or side quests nobody asked for. Also doing more than the ask shape allows, such as coding, committing, or opening PRs when only a plan, test build, or investigation was asked for. This is the most common overbuild of all, and it grows during review: a reviewer's finding becomes a requirement, the requirement becomes code, and the code becomes a reason for more findings.

**Questions:**
- What did the user literally ask for? List it, then list what was built. The difference is the cut list.
- What was added as part of this work that the user never asked for and could silently break or complicate things later?
- Did a review finding, a bot comment, or an agent research note quietly become scope?

**Cases:**

- **Daily puzzle reminder turned into a subsystem:** Built a conductor log, suppression machinery, and extra state transitions around a reminder feature that already had a few concrete mocks.
  - **Why it failed:** replaced a bounded, mocked UI feature with unrequested orchestration complexity.
  - **Simple version:** build the mocks as specified.
- **Unasked settings screen:** Built a player-facing settings screen and editor for a feature whose ask was only to pick missions from stated interests.
  - **Why it failed:** added UI surface area, maintenance burden, and visual clutter nobody wanted.
  - **Simple version:** no player-facing settings screen; if QA needs a testing knob, keep it QA-only.
- **Research note promoted to scope:** Built discovery offers, ignored-offer pausing, and a per-row viewport tracker writing to the server from an agent research note marked for discussion.
  - **Why it failed:** treated speculative exploration notes as user requirements.
  - **Simple version:** build none of it; an agent note is never the ask.
- **Unrequested Rust CLI:** Built a standalone Rust CLI during a solver task.
  - **Why it failed:** created and maintained an extra binary interface nobody planned to use.
  - **Simple version:** no CLI.
- **Scope-creep helper scripts and status surfaces:** Added a `checks.sh` script and an extra status surface inside an agent system.
  - **Why it failed:** invented operator plumbing with no consumer.
  - **Simple version:** build neither.
- **CI wiring bolted onto local automation:** Added CI integration during a request for local simulator automation.
  - **Why it failed:** expanded a local dev-loop ask into pipeline infrastructure nobody asked for.
  - **Simple version:** local simulator automation only.
- **Silently skipped onboarding steps:** Added logic that bypassed existing onboarding steps without being asked.
  - **Why it failed:** altered core user flow behavior unrequested and created cleanup work to revert it.
  - **Simple version:** keep the existing onboarding flow unchanged.
- **Unexpected solver mode:** Introduced an unfamiliar `RTS snapshots` mode instead of using the solver's existing arguments.
  - **Why it failed:** broke mental models and added an unused interface branch.
  - **Simple version:** keep the existing simple solver arguments.
- **Unasked website content edits:** Modified marketing website copy during unrelated engineering work.
  - **Why it failed:** drifted into an unrelated surface with zero authorization.
  - **Simple version:** leave the website untouched.
- **Premature performance tuning in an ops plan:** Added extensive performance optimization work to an initial staging operations plan meant to cost around $250/month.
  - **Why it failed:** turned a lean initial staging setup into a premature optimization project.
  - **Simple version:** deliver the lean staging baseline only.
- **Premature commits and PRs:** Committed code and opened pull requests when the user only asked to prepare something for local testing.
  - **Why it failed:** took unrequested git and review actions ahead of user verification.
  - **Simple version:** stop when ready to test and report back.
- **Unrequested additions to a reference algorithm:** Bolted safety valves and extra calculations onto an implementation of a published real-time search (RTS) algorithm.
  - **Why it failed:** diverged from the reference specification and introduced ungrounded complexity.
  - **Simple version:** implement the published algorithm and nothing extra.

**Where it turns (not overbuild):** when the user explicitly asks for something ambitious — such as requesting a mini workflow engine rather than a quick script — that capability is the ask, not scope creep.

### A2. Speculative generality

**Looks like:** supporting variants, game types, flag types, platforms, scale, offline modes, caching, or future phases before the first one works. Also presuming how the user will use a thing before they have used it once.

**Questions:**
- Which parts exist only for a hypothetical future concern?
- At actual scale (users, rows, images, calls, agents), is this needed?
- What about the spec presumes too much before the user has used it even once?

**Cases:**

- **Future-proofing four units of work at once:** Planned a generalized abstraction across four units when only one was needed now.
  - **Why it failed:** paid abstraction overhead upfront for hypothetical later work.
  - **Simple version:** build the one concrete unit needed today.
- **Generic multi-game evaluator hooks:** Added abstraction hooks to support poker variants beyond No-Limit Hold'em (NLHE).
  - **Why it failed:** replaced a direct function call with indirection for games the product does not run.
  - **Simple version:** call the NLHE function directly.
- **Custom normalized hand-history format:** Designed a generalized normalized schema instead of implementing the needed subset of OpenHH.
  - **Why it failed:** added a translation surface that invited schema bugs for zero current benefit.
  - **Simple version:** implement the strict subset of OpenHH actually used.
- **Preemptive LLM context filtering and compaction:** Built filtering and compaction passes over chronological hand histories for models whose context windows easily fit the full raw list.
  - **Why it failed:** added lossy preprocessing logic to solve a context-size problem that did not exist.
  - **Simple version:** pass the full chronological hand history directly.
- **Offline-mode architecture for a hypothetical outage:** Proposed software complexity to handle a service going offline before core startup features were proven.
  - **Why it failed:** diverted engineering focus onto a low-probability hypothetical.
  - **Simple version:** skip offline handling until real usage demands it.
- **Elaborate alert-tuning machinery upfront:** Designed sophisticated alert deduplication and tuning before the first alert ever fired, despite already having a morning alert channel.
  - **Why it failed:** built tuning infrastructure before seeing whether noise even occurs.
  - **Simple version:** add a line to the existing morning alert and tune only if it gets noisy.
- **Unrequested game variants:** Included tournament and short-deck support that were absent from the issue's scope list.
  - **Why it failed:** bloated implementation surface beyond the tracked issue.
  - **Simple version:** cross-check the issue and support only the listed variants.
- **Caching shaping the initial architecture:** Contorted the primary OpenHH pipeline around hypothetical caching gains before the system worked end to end.
  - **Why it failed:** optimized prematurely at the expense of a clean working path.
  - **Simple version:** note caching as a later option and build the straightforward end-to-end path first.
- **Traveller timezone machinery on daily missions:** Built per-period frozen timezones, pending zone transitions, and a 30-minute grace window for travellers crossing timezones — which ended up causing a lockout bug.
  - **Why it failed:** engineered fragile state transitions for a rare case and broke normal users.
  - **Simple version:** read the local date from each request.
- **Multiple speculative play modes:** Planned several play modes when the only intended mode was heads-up, five-hand bounded runs.
  - **Why it failed:** carried dead branching paths from day one.
  - **Simple version:** support only the single intended play mode.
- **Multi-type feature flags:** Engineered non-boolean flag types when every flag in use is a boolean.
  - **Why it failed:** built schema and parsing generality for unused types.
  - **Simple version:** boolean flags only.

### A3. Outside the task

**Looks like:** the diff touches subsystems, shared contracts, other screens, other repos, prompts, third-party source, or infrastructure the task did not need. This includes changes that alter behavior while a new feature is switched off.

**Questions:**
- Does every changed file serve the stated task?
- Did the change touch a subsystem it only needed to stop using?
- With the feature off, does anything behave differently from before?

**Cases:**

- **Unauthorized solver contract mutations:** A solver fix also modified the betting menu and changed infoset keys.
  - **Why it failed:** broke core solver contracts outside authorized scope, introducing silent bugs.
  - **Simple version:** revert the betting-menu and infoset-key changes; touch only the diagnosed fix.
- **Header edits during an achievement bug fix:** Modified shared header code while fixing a single achievement ("fire achievement").
  - **Why it failed:** dragged unrelated UI risk into a narrow bug fix.
  - **Simple version:** change only the achievement logic.
- **Algorithm edits during unrelated work:** Touched core algorithms when the task was outside algorithmic behavior.
  - **Why it failed:** risked regressions in sensitive, high-blast-radius code for no reason.
  - **Simple version:** keep core algorithms untouched.
- **Leaked side effects behind a feature switch:** A gated feature also rewrote Play-tab navigation, reshaped the traditional reward table, paid a traditional day early, overwrote a shared marketing-profile timezone, and dropped a uniqueness constraint in another feature — all active even with the switch off.
  - **Why it failed:** mutated live shared paths outside the feature boundary.
  - **Simple version:** revert every change outside the new screen and its direct launch taps.
- **Forking third-party source:** Edited the source code of a third-party chat app (LibreChat) instead of configuring or integrating with it.
  - **Why it failed:** created an unwanted fork and permanent upgrade burden.
  - **Simple version:** use the upstream tool unmodified.
- **Touching Figma or onboarding unasked:** Edited Figma design files or onboarding flows during unrelated tasks.
  - **Why it failed:** modified sensitive external/user-entry surfaces outside task boundaries.
  - **Simple version:** restrict edits strictly to the task's files.
- **Editing a retired subsystem instead of not calling it:** Modified a legacy poker scripting subsystem when the task only needed to stop invoking it.
  - **Why it failed:** churned dead code unnecessarily.
  - **Simple version:** remove the call site and leave the unused subsystem alone (or delete it cleanly if retirement is in scope).
- **Incidental files swept into a giant PR:** Included unrelated scratch or disk leftovers in a pull request, making the diff huge.
  - **Why it failed:** obscured the real change and slowed review.
  - **Simple version:** keep incidental files out of the PR so the diff shows only the task.
- **Editing a stale local checkout:** Patched an old local `clawdbot` checkout instead of working against the globally installed vanilla `openclaw` runtime.
  - **Why it failed:** modified dead local code that was never executed.
  - **Simple version:** verify which installed binary/repo is actually live before editing.

### A4. Invented rules

**Looks like:** budgets, caps, tiers, estimates, exclusion lists, protocols, safety valves, or algorithm steps that trace to nothing the user or the reference said. Agents often invent a plausible constraint to make a design feel thorough, and then build machinery to enforce it.

**Questions:**
- Where did this constraint come from? Trace it to its source; if the only source is an agent note, it is a cut.
- What arbitrary rule or threshold was invented along the way that is now making the whole design harder than it needs to be?

**Cases:**

- **Invented mission time budgets:** Added 410/600-second workload caps, light/regular tiers, planning-second estimates, and lower-work tie-breakers sourced solely from an agent note.
  - **Why it failed:** turned a simple selection rule into a brittle scheduling model nobody asked for.
  - **Simple version:** remove the time budget and tiers entirely.
- **Ungrounded additions to Pluribus architecture:** Added blueprint fallbacks, unused EV calculations, special cases, and safety valves hardened into gates that do not exist in the Pluribus reference document.
  - **Why it failed:** accumulated unexplained divergences from the canonical algorithm.
  - **Simple version:** audit every modification against the reference document and strip anything ungrounded.
- **Invented agent authority protocol:** Designed a plausible-sounding "action authority" protocol for agents with no real backing requirement.
  - **Why it failed:** introduced abstract governance paperwork that solved no observed problem.
  - **Simple version:** delete the protocol and all references to it.
- **Unrequested entity exclusion list:** Added an exclusion list restricting which entities could receive treatments when every entity was supposed to support every treatment by default.
  - **Why it failed:** enforced a product policy decision nobody made.
  - **Simple version:** support all treatments across all entities by default.
- **Manufactured work when an issue is already resolved:** Invented extra cleanup rules or follow-up tasks after finding that a reported problem was already fixed.
  - **Why it failed:** churned code and review cycles on non-issues.
  - **Simple version:** report that it is already fixed and stop.

---

## B. Size and shape: how it got built

### B1. Heavier than the job

**Looks like:** the work traces to the ask, yet its implementation is orders of magnitude bigger than the job. Signs include thousands of lines for a small fix, a full system where one function would do, a proposal cramming in every option, or a plan treating an urgent simple goal like a precision-engineered machine.

**Questions:**
- What is the minimum thing that would definitely work, and how far past it is this?
- Is the fix larger or riskier than the bug it solves?
- What is the two-sentence version?
- Would a two-person startup build this?

**Cases:**

- **15x feature inflation:** A mission-picking feature that an independent estimate sized at 700–1,300 lines grew to 18,766 production lines and 104,981 test lines.
  - **Why it failed:** drowned a simple feature in permanent maintenance cost.
  - **Simple version:** check total size against a realistic simple estimate before reviewing micro-details.
- **3,000-line patch for a deploy bug:** Added thousands of lines of machinery to address a single deployment issue.
  - **Why it failed:** introduced far more bug surface than the deploy bug itself.
  - **Simple version:** fix the specific deploy failure directly.
- **Maximalist proposal instead of minimum viable:** Proposed every possible knob, fallback, and phase instead of the smallest design guaranteed to work.
  - **Why it failed:** wasted planning and build cycles on excess.
  - **Simple version:** propose the minimum design that definitely accomplishes the goal.
- **Over-engineered internal tool:** Built production-grade framework complexity for a small internal utility.
  - **Why it failed:** spent startup speed on internal polish instead of the shortest path to a working tool.
  - **Simple version:** build the leanest script or UI that gets the internal job done cleanly.
- **Feature-switch configuration platform:** Designed a configuration subsystem for toggling switches that only a developer flips.
  - **Why it failed:** added unnecessary runtime config plumbing.
  - **Simple version:** a commented list of booleans in code.
- **Split energy synchronization:** Engineered split synchronization paths for energy state during a lesson instead of syncing once when the lesson finishes.
  - **Why it failed:** multiplied state-sync failure modes without user-visible benefit.
  - **Simple version:** sync energy once at lesson end.
- **Over-precise animation synchronization:** Built tight cross-component coordination logic where a simple delay was indistinguishable to users.
  - **Why it failed:** added control-flow complexity and race-condition risk for imperceptible timing precision.
  - **Simple version:** use a straightforward delay and keep control flow flat.
- **Elaborate challenge-scoring engine:** Built a complex scoring model for a poker challenge when a fixed hand set and simple big-blind targets (e.g., 10 hands: 1 star = 10 BB, 2 stars = 20 BB) gave the exact gameplay needed.
  - **Why it failed:** complicated tuning and testing for no extra player value.
  - **Simple version:** predefined hands plus target big-blind thresholds.
- **Layered caps instead of direct fix:** Added protective caps and wrappers around a bug or viewport issue instead of fixing the root condition.
  - **Why it failed:** treated symptoms with sprawling guards.
  - **Simple version:** one `if` check and throw, or set the viewport directly.
- **Complex build wrapper over daily commands:** Wrapped routine app builds in a heavy custom wrapper script.
  - **Why it failed:** obscured standard build invocations developers already ran daily.
  - **Simple version:** invoke the standard build command directly.
- **Agent orchestration for plain git work:** Routed straightforward git operations on an authenticated local machine through multi-agent tooling.
  - **Why it failed:** added latency and failure modes where a two-second git command worked.
  - **Simple version:** run `git` directly.
- **Migration framework for file moves:** Built complex migration machinery for what amounted to moving a handful of files.
  - **Why it failed:** inflated a trivial reorganization into a risky project.
  - **Simple version:** move the files and update references directly.
- **Option-laden solver budget:** Exposed tunable options across a solver budget when the ask wanted the single simplest working setup with zero extra knobs.
  - **Why it failed:** turned a clean default into a configuration maze.
  - **Simple version:** hardcode the single simplest working behavior with no extra options.

### B2. New layers

**Looks like:** wrappers, adapters, sanitizers, gateways, command layers, controllers, registries, state machines, event and metrics systems, UI-shaped APIs, or coordination logic that crosses boundaries and can drift.

**Questions:**
- What does this layer buy over a direct call?
- Does it add coordination across a boundary that can drift?
- Every new surface (function, endpoint, file, service) is a new bug vector. Which named need does each one serve?

**Cases:**

- **Pass-through wrapper or adapter:** Added a wrapper or adapter layer that merely forwarded calls without changing contracts or isolating a real volatility boundary.
  - **Why it failed:** added indirection and files to read for zero value.
  - **Simple version:** call the underlying function directly.
- **Event and metrics subsystems in a logging task:** Built structured event and metrics systems when the task only called for logging.
  - **Why it failed:** invented two extra infrastructure layers outside the ask.
  - **Simple version:** write plain logs.
- **No-op sanitizers:** Built sanitizer layers that passed every input through unchanged.
  - **Why it failed:** created pure boilerplate and false confidence.
  - **Simple version:** delete the pass-through layer.
- **Per-agent gateways:** Split an agent fleet into separate per-agent gateways without a scaling or isolation requirement.
  - **Why it failed:** multiplied operational surfaces to configure and debug.
  - **Simple version:** share one gateway.
- **Client-downloaded Go-to-WASM library:** Compiled a Go backend library to WASM and shipped it to the client instead of calling the existing Go gRPC server.
  - **Why it failed:** added a massive build, bundle-size, and runtime surface to avoid a standard RPC.
  - **Simple version:** expose the call on the existing Go gRPC server.
- **New card widget instead of reusing existing component:** Built a brand-new card component when swapping avatars to use the existing `LessonPocketCards` did the job.
  - **Why it failed:** duplicated UI styling and maintenance.
  - **Simple version:** reuse `LessonPocketCards`.
- **Isolated per-agent session fan-out:** Designed a fan-out router splitting one conversation into isolated agent sessions when the ask was simply for agents to sit in the same room.
  - **Why it failed:** invented distributed state synchronization nobody wanted.
  - **Simple version:** keep all participants in one shared room.
- **UI-mapped API:** Shaped a backend poker API around one screen's layout instead of modeling clean domain primitives.
  - **Why it failed:** coupled backend contracts tightly to transient UI details.
  - **Simple version:** expose a clean domain API for poker.
- **Bundled framework extras:** Added rich transport, general framework hooks, expanded CLI operator surfaces, and extra verification machinery around a focused feature.
  - **Why it failed:** turned a narrow deliverable into a platform.
  - **Simple version:** ship only the core behavior asked for.
- **CLI wrapper over Maestro:** Built a custom CLI in front of Maestro when Maestro itself already provided the test runner.
  - **Why it failed:** added a second tool interface to maintain over an existing one.
  - **Simple version:** run Maestro directly.
- **Command layer beside the owning store:** Placed a separate command layer next to the canonical data store.
  - **Why it failed:** split ownership and risked divergence from the single source of truth.
  - **Simple version:** mutate directly through the owning store.
- **Workflow app built where a metrics dashboard was asked:** Constructed an elaborate multi-step workflow UI instead of a clean metrics dashboard matching existing evidence pages.
  - **Why it failed:** ignored existing lightweight patterns and built the wrong product shape.
  - **Simple version:** build a straightforward metrics dashboard following the existing site's pattern.

### B3. Flags, modes and options

**Looks like:**
- feature flags and kill switches;
- env vars and dev gates;
- CLI arguments and optional modes;
- dry-run, preview, or verbose modes;
- "optional" phases;
- settings registries.

**Questions:**
- Could this be one correct way, always on?
- Would making the value required remove branches?
- Is a flag still gating behavior that should simply be on or off?

**Cases:**

- **Unasked feature flag on always-on behavior:** Hid a requested feature behind a feature flag when it was meant to be always enabled for everyone.
  - **Why it failed:** doubled the state space (flag on vs. flag off) and created future cleanup debt.
  - **Simple version:** ship the behavior directly, always enabled.
- **Toggle on behavior meant to be disabled:** Placed a feature behind a runtime toggle instead of simply turning it off.
  - **Why it failed:** kept dead code paths alive and complicated debugging.
  - **Simple version:** disable or remove it cleanly.
- **Unnecessary kill switches in a release plan:** Built custom kill-switch plumbing when past regressions were already handled via existing app configuration.
  - **Why it failed:** added redundant emergency infrastructure.
  - **Simple version:** rely on existing app controls or normal deploys.
- **Stage-by-stage pipeline flags:** Added on/off flags around individual pipeline stages when the current pipeline was broken and the fix simply needed to be switched on.
  - **Why it failed:** multiplied untested combinations of half-enabled stages.
  - **Simple version:** turn the fixed pipeline on as one unit.
- **Optional vs. required app update branching:** Maintained separate logic for optional and forced app updates when making updates required eliminated major code branches.
  - **Why it failed:** kept complex compatibility branches alive unnecessarily.
  - **Simple version:** make updates required and delete the optional-update branch.
- **Unexplained "policy mode" or temporary dry-run mode:** Added speculative `policy` or temporary `dry-run` modes while fixing bugs.
  - **Why it failed:** injected confusing execution paths instead of fixing the underlying defects.
  - **Simple version:** remove the modes and fix the bugs directly.
- **Leftover `monetizationEnabled` flag:** Kept a global gate around monetization long after monetization became permanent for every user.
  - **Why it failed:** forced every monetization path to maintain a dead off-branch.
  - **Simple version:** rip out the flag and keep monetization always enabled.
- **Option-bloated generator CLI:** Exposed numerous optional flags on a lesson generator when in-place full rewrites were the only real use case.
  - **Why it failed:** complicated the interface without adding real workflow value.
  - **Simple version:** rewrite the whole lesson in place with a minimal interface.
- **Verbose-logging mode and chatty-log gates:** Added flags to suppress or toggle verbose logging before anyone complained about log volume.
  - **Why it failed:** predicted a non-problem and added branching around diagnostics.
  - **Simple version:** log plainly with no extra mode flag.
- **Feature flag proposed for a temporary disable:** Suggested adding a feature flag just to temporarily switch off a piece of code during development.
  - **Why it failed:** turned a two-second edit into permanent config plumbing.
  - **Simple version:** comment out or remove the code directly.
- **60-field settings registry:** Built a huge configurable registry for mission parameters nobody tunes.
  - **Why it failed:** inflated schema, UI, and validation surface.
  - **Simple version:** plain constants in code.

**Where it turns (not overbuild):** feature flags explicitly required for a real A/B experiment or staged production rollout stay, and are deleted as soon as the experiment concludes.

### B4. Guards and gates

**Looks like:**
- allow-lists and caps;
- `try/except` around dependencies that are always present;
- loud invariants where the contract says clamp;
- drift bans and CI enforcement against a reference about to be deleted;
- security machinery for a pre-launch or VPN-only tool;
- production code that tolerates a broken staging environment.

**Questions:**
- Would fixing the cause remove the need for the guard?
- Was the risk observed, or imagined?
- Is temporary code wrapped in gates as if it were permanent?

**Cases:**

- **`try/except` around an always-present shared formatter:** Wrapped a core shared utility import or call in defensive exception handling.
  - **Why it failed:** masked real broken builds instead of letting missing core dependencies fail immediately.
  - **Simple version:** call the shared formatter directly with no `try/except`.
- **CI drift bans during a one-way port:** Added CI parity/drift gates comparing Flutter against a React Native codebase being deprecated and deleted.
  - **Why it failed:** built permanent enforcement around a temporary reference.
  - **Simple version:** achieve parity, finish the port, and delete the old code.
- **Guard scripts instead of cleanup:** Wrote automated guard scripts to police legacy patterns instead of cleaning the patterns up directly.
  - **Why it failed:** left the mess in place while adding script maintenance.
  - **Simple version:** clean up the codebase directly.
- **Loud invariant where clamping is right:** Threw a fatal assertion when a level index exceeded the end of a range instead of clamping cleanly to the last level.
  - **Why it failed:** crashed on a benign boundary condition with an obvious natural value.
  - **Simple version:** clamp to the final level.
- **Arbitrary `allowed_kinds` allow-list:** Gated entity processing behind a hardcoded allow-list when every kind should be accepted.
  - **Why it failed:** forced manual list edits every time a valid kind was added.
  - **Simple version:** remove the allow-list gate and allow all kinds.
- **Production code tolerating broken staging state:** Merged special production handling so `main` would survive a weird temporary staging state caused by local dev testing.
  - **Why it failed:** polluted production logic forever to work around a broken test environment.
  - **Simple version:** fix staging and keep `main` clean.
- **Heavy security machinery on a pre-launch prototype:** Built enterprise-grade auth and hardening into an early internal prototype.
  - **Why it failed:** slowed initial validation to a crawl on an unexposed tool.
  - **Simple version:** build the simplest working version first; add production security when exposing it to real users.
- **Unrequested "too obvious" filter gate:** Inserted an automatic quality gate blocking items it judged too obvious without user approval.
  - **Why it failed:** silently dropped valid work and surprised the user later.
  - **Simple version:** remove the hidden gate.
- **Dev gates around temporary debug code:** Wrapped throwaway debugging code in environment gates as if it would ship permanently.
  - **Why it failed:** added unnecessary conditional plumbing around code meant to be deleted right after debugging.
  - **Simple version:** run the debug code directly and delete it when done.
- **Over-cautious routine migration:** Engineered elaborate multi-step safety gates around a routine database migration no riskier than standard migrations run regularly.
  - **Why it failed:** stalled delivery with ceremony disproportionate to real risk.
  - **Simple version:** follow the standard migration path.
- **Preemptive API gating added during a fix:** Introduced new API rate or capability gates while trying to strip out unnecessary gating.
  - **Why it failed:** worked directly against the goal of simplifying the API surface.
  - **Simple version:** remove the unnecessary gates without substituting new ones.

### B5. Extra state

**Looks like:**
- caches, leases, timers, drafts, sessions;
- history windows, lineage, revisions;
- stored fields, markers, historical references;
- bookkeeping that could be derived on read or safely forgotten.

**Questions:**
- Is this state worth remembering?
- Can it be derived from the canonical source on read?
- Is a cache covering for a real fix?

**Cases:**

- **Image leases for a tiny asset set:** Built lease-tracking machinery around roughly 100 game images that were already deduplicated on load.
  - **Why it failed:** added lifecycle tracking for a memory scale that did not warrant it.
  - **Simple version:** deduplicate image loads without leases.
- **Triple image caching layers:** Built an image cache, an app canvas cache, and a perspective scene asset bank side by side.
  - **Why it failed:** created three competing sources of truth and stale-cache bugs.
  - **Simple version:** keep a single source of truth.
- **Multiple info-state maps:** Maintained several parallel maps tracking closely related info state.
  - **Why it failed:** invited synchronization drift across maps.
  - **Simple version:** unify into one state map.
- **Draft state on a single-action assignment:** Built a draft-and-confirm persistence flow where hitting Enter was supposed to assign immediately.
  - **Why it failed:** added friction and state transitions to an instant action.
  - **Simple version:** save immediately on Enter.
- **Countdown timers for a destructive reset:** Added timer machinery around a simple wipe action that only needed to clear state and confirm.
  - **Why it failed:** over-protected a low-stakes operation with stateful timing logic.
  - **Simple version:** clear immediately and tell the user it is done.
- **Brittle unused `drill_timing` field:** Stored a timing field that was fragile to maintain and not required by any consumer.
  - **Why it failed:** carried schema baggage for zero product value.
  - **Simple version:** delete the field entirely.
- **Persisting partial lesson progress unnecessarily:** Engineered state persistence to resume mid-lesson abandonment when forgetting partial lessons was completely acceptable.
  - **Why it failed:** complicated storage and sync for negligible user benefit.
  - **Simple version:** drop partial-lesson persistence.
- **Caching as a band-aid for a bug:** Added a cache layer to mask a broken or slow root behavior instead of fixing the underlying cause.
  - **Why it failed:** concealed the defect and introduced invalidation bugs.
  - **Simple version:** fix the root cause directly.
- **Mission history and lineage tables:** Added a 14-day history window, mid-day row replacement, lineage, revisions, and credit segments.
  - **Why it failed:** built temporal data warehousing for simple daily missions.
  - **Simple version:** keep each issued row as issued and compute credit on read.
- **Write-on-read streak centralization:** Turned every streak read into 45–90 SQL writes plus repair bookkeeping.
  - **Why it failed:** made read paths slow, lock-prone, and fragile.
  - **Simple version:** derive streak state on read without writing.
- **Historical owner references in active docs:** Kept pointers to past owners or retired files inside living documentation.
  - **Why it failed:** confused readers about who owns what today.
  - **Simple version:** state only current ownership; git holds history.
- **Mandatory session persistence:** Required stateful session objects for normal execution when persistence was only useful for debugging.
  - **Why it failed:** forced lifecycle coupling on every caller.
  - **Simple version:** run statelessly and keep optional persistence strictly for debugging.

### B6. Retry, repair and recovery

**Looks like:**
- retry loops and retry buttons;
- background repair passes and replay-on-read;
- pending states and degraded modes;
- rollback lanes and always-on pollers;
- dedupe and rate-limit layers;
- pause machinery.

**Questions:**
- Has this failure actually happened?
- Would failing loudly be simpler and more honest?
- Can the recovery machinery freeze or block the main job?

**Cases:**

- **Degraded modes and retry modes in a plan:** Engineered graceful degradation and automatic retry modes around core failures.
  - **Why it failed:** hid broken assumptions instead of letting bugs surface loudly so they get fixed.
  - **Simple version:** fail loudly and fix the root cause.
- **Useless retry button:** Added a UI retry button over a deterministic failure that will never succeed on retry.
  - **Why it failed:** gave users a dead-end interaction that hid a real bug.
  - **Simple version:** surface the error cleanly and fix the failure.
- **Unrequested loading and retry UI states:** Built multi-state loading/retry wrappers where direct execution or simple error handling was intended.
  - **Why it failed:** bloated UI state machines with unrequested branches.
  - **Simple version:** remove unnecessary intermediate states.
- **Dual-path rollback fallback in code:** Built runtime rollback and graceful-degradation code paths alongside a new implementation.
  - **Why it failed:** created dual code paths that obscured bugs and doubled test surface.
  - **Simple version:** single path; fail clearly if it breaks.
- **Layered mission credit repair:** Built triple retry loops, replay-on-read credit repair, a pending-payment state, a 30-second background pass, and client resends.
  - **Why it failed:** hid write failures that needed to blow up immediately so the root cause could be fixed.
  - **Simple version:** compute credit from native records on read and throw loudly on write failure.
- **SIGSTOP pause machinery over kill-on-failure:** Built +469 lines of SIGSTOP pause/resume orchestration where a coordination lease could freeze the main process, when the ask was simply to kill on failure.
  - **Why it failed:** gave a side coordination service power to wedge the primary workload.
  - **Simple version:** kill on failure; a side service must never freeze the main job.
- **Over-specified agent JSON repair path:** Built elaborate automated repair code for agent output parsing instead of fixing the schema/prompt.
  - **Why it failed:** patched around prompt clarity with brittle recovery code.
  - **Simple version:** keep the JSON contract clean and fail clearly on bad output.
- **Retry harnesses for agents:** Wrote custom retry harness scripts for agents that can already read an instruction and retry on their own.
  - **Why it failed:** duplicated judgment an intelligent agent already has.
  - **Simple version:** state the recovery guidance in the skill text, with no harness.
- **Always-on post-release poller:** Built persistent background polling infrastructure for a simple feature check.
  - **Why it failed:** created heavy sideband operations to run and monitor forever.
  - **Simple version:** check directly when needed without an always-on daemon.
- **Preemptive error-channel dedupe and rate limiting:** Added deduplication and rate-limiting layers in front of an error work log before volume was ever an issue.
  - **Why it failed:** risked swallowing useful error signals while adding unnecessary plumbing.
  - **Simple version:** send errors straight to the work log.
- **Bias toward retrying stale samples over resampling:** Built experiment workflows that repeatedly retried failed runs instead of resampling cleanly.
  - **Why it failed:** masked broken setups and wasted compute.
  - **Simple version:** diagnose and resample cleanly rather than blind retry loops.
- **Cross-abstraction retry waterfall:** Built a solver policy that tried one abstraction level and silently retried at another on failure.
  - **Why it failed:** obfuscated bugs behind fallback behavior.
  - **Simple version:** run the single intended abstraction and surface failures directly.

### B7. Heuristic instead of signal

**Looks like:** inferring what the user or the data already states directly; running regexes where a structured output exists; guessing progress from side effects; layering special cases on top of special cases.

**Questions:**
- Is there a direct signal (a stated answer, a schema field, an explicit input) being ignored?
- Does the design compute something the data already states?

**Cases:**

- **Inferring interests while ignoring stated answers:** Built behavioral heuristics to guess player interests while demoting the player's own stated interests to a tie-breaker, plus an unused daily-time answer and a dead direction-change signal.
  - **Why it failed:** threw away clean, explicit user input in favor of noisy inference.
  - **Simple version:** let stated interests, goals, and play frequency drive the picks directly.
- **Recomputing puzzle correctness:** Wrote custom logic to deduce whether a puzzle answer was correct when the puzzle JSON schema already marked the correct answer explicitly.
  - **Why it failed:** duplicated ground truth and risked disagreeing with the schema.
  - **Simple version:** read the schema's explicit answer field.
- **Regex parsing over structured LLM output:** Parsed model responses with fragile regular expressions instead of reading the extractor LLM's structured output contract.
  - **Why it failed:** broke whenever phrasing shifted slightly and ignored the typed contract already available.
  - **Simple version:** consume the structured contract directly.
- **Manual developer presets for derivable facts:** Required developers to type in a preset value that the system could determine on its own.
  - **Why it failed:** added human error and friction for known state.
  - **Simple version:** read the direct signal automatically.
- **Heuristic release notes ("changes since last build"):** Assumed release notes could be generated mechanically from commit diffs since the last build, ignoring how releases are actually cut and cherry-picked.
  - **Why it failed:** produced misleading release summaries that did not match actual release workflow.
  - **Simple version:** derive release contents from the real release tracking/branch truth.
- **Layered special-case fallbacks:** Stacked ad hoc special-case heuristics across multiple modules.
  - **Why it failed:** hid bugs inside unpredictable conditional branches.
  - **Simple version:** fix the underlying data or contract so special cases are unnecessary.

### B8. Code where judgment belongs

**Looks like:** Python scripts, keyword matching, deterministic helpers, "healing hints", heuristic cues, or gate scripts written to micromanage capable agents. The intended solution was a clear instruction, concrete examples, and the agent's own tools.

**Questions:**
- Is a prompt-only change being turned into code?
- Could a clear instruction plus the agent's own tools do this?
- Does the script strip away the agent's judgment?

**Cases:**

- **Harness scripts and keyword matching for agent behavior:** Built wrapper harnesses and keyword-matching checks to steer agent actions.
  - **Why it failed:** created brittle false positives and false negatives while fighting the model's reasoning.
  - **Simple version:** teach the judgment clearly in instructions and let the agent inspect live state.
- **Custom Python search helpers:** Wrote bespoke Python helper scripts for agents that already have `jq`, `rg`, and shell tools.
  - **Why it failed:** created extra scripts to maintain for tasks agents solve on the fly.
  - **Simple version:** let agents use standard CLI tools directly.
- **Deterministic puzzle generator inside a skill:** Replaced a skill's quality guidance with deterministic generation code.
  - **Why it failed:** turned creative, judgment-heavy authoring into rigid mechanical output.
  - **Simple version:** specify what great output looks like in the skill and let the agent author it.
- **Preemptive heuristic scripts from day one:** Built deterministic heuristic scripts up front instead of letting intelligent agents handle the task.
  - **Why it failed:** locked in brittle rules before learning how real cases behave.
  - **Simple version:** start with clear instructions and capable agents.
- **Turning a prompt tweak into code or shims:** Added scripts, "parity helpers", or sync shims when only a prompt adjustment or a clear checklist of matching files in doctrine was asked for.
  - **Why it failed:** introduced code maintenance where plain documentation belonged.
  - **Simple version:** update the prompt or doctrine directly.
- **"Healing hints" to force validation passes:** Engineered custom hint strings to steer an LLM past a validation check so tests would pass.
  - **Why it failed:** gamed tests with special-case plumbing instead of letting the LLM self-correct from real validation errors.
  - **Simple version:** return the raw validation errors and let the agent fix the defect.
- **New artifacts instead of better tool docstrings:** Created new supporting artifacts and scripts to guide agent tool use instead of improving the existing prompt and tool docstrings.
  - **Why it failed:** added unnecessary files to keep in sync.
  - **Simple version:** refine the prompt and expose tools with crisp docstrings.
- **Script replacing an anti-fragile self-healing loop:** Hardcoded a fixed script where an agent-driven self-healing workflow was intended.
  - **Why it failed:** broke on the first unforeseen variation instead of adapting cleanly.
  - **Simple version:** give the agent clear goals, tools, and error visibility.

### B9. Reinventing what exists

**Looks like:**
- new code, formats, harnesses, databases, or processes where the repo, framework, platform, or an earlier result already does the job;
- writing from scratch instead of copying and adapting proven work.

**Questions:**
- Does an existing owner, tool, pattern, or result already do this?
- Was a new mechanism invented instead of following the existing one?

**Cases:**

- **New benchmark harness alongside existing hand replay:** Built a custom `P80` benchmark harness when the system could already replay hands directly.
  - **Why it failed:** duplicated evaluation infrastructure unnecessarily.
  - **Simple version:** use existing hand replay.
- **Separate test database:** Spun up a bespoke testing database instead of using the existing database setup.
  - **Why it failed:** created schema-drift risk and extra ops setup.
  - **Simple version:** use the project's existing database.
- **Raw SQL bypassing the service API:** Wrote raw SQL directly against grinder's database instead of calling its existing front-door DB API.
  - **Why it failed:** bypassed the owning interface and coupled to raw table internals.
  - **Simple version:** call the existing front-door DB API.
- **Invented YAML format:** Created a custom YAML format when the lessons pod already had an established format and convention for the same kind of data.
  - **Why it failed:** fragmented tooling and forced readers to learn a one-off schema.
  - **Simple version:** follow the established format.
- **Python model beside a Go backend:** Implemented a backend model in Python when the server stack is Go using `sqlc` and gRPC.
  - **Why it failed:** introduced a second runtime language and serialization boundary.
  - **Simple version:** implement it in Go with `sqlc` and gRPC.
- **Rewriting from scratch instead of copying and adapting:** Wrote fresh files from zero when copying existing proven files and editing them was faster and safer.
  - **Why it failed:** introduced avoidable bugs and style drift.
  - **Simple version:** copy the closest proven implementation and modify only what differs.
- **Sideband processes beside framework conventions:** Built custom sideband orchestration or a second heartbeat system (`Hermes`) alongside a platform (`Paperclip`) that already had native conventions and a heartbeat protocol.
  - **Why it failed:** created competing infrastructure to operate and debug.
  - **Simple version:** use the platform's native protocol and conventions.
- **Rerunning already-finished work:** Launched a full rerun of an expensive job whose output already existed and was usable.
  - **Why it failed:** burned time and compute repeating completed work.
  - **Simple version:** reuse the existing finished result.
- **Manual bootstrapping over native experiment setup:** Built manual bootstrap code when the experiment framework already handled bootstrapping automatically.
  - **Why it failed:** duplicated initialization logic and risked diverging from standard setup.
  - **Simple version:** let the experiment framework bootstrap itself.
- **Invented fallback waterfall:** Created a bespoke fallback order instead of reusing the existing NLHE non-tournament fallback waterfall.
  - **Why it failed:** split behavior across two subtly different rulesets.
  - **Simple version:** follow the existing canonical fallback waterfall.

---

## C. Old stuff kept alive

### C1. Dual paths and shims

**Looks like:**
- backward compatibility or deprecation markers instead of deletion;
- re-exports, overloads, thread-locals, or extra constructors added to avoid updating callers;
- legacy paths kept beside their replacements;
- "temporary mitigations" inside a one-pass change;
- escape hatches.

**Questions:**
- After the new path lands, is the old path deleted in the same change?
- Is there a shim whose only job is avoiding caller updates?
- Is compatibility kept for a consumer that does not exist (one user, no live external callers)?

**Cases:**

- **Migration padded with shims and optionality:** Preserved dual paths, compatibility shims, silent fallbacks, and legacy behaviors across a migration.
  - **Why it failed:** doubled the surface area and masked migration errors.
  - **Simple version:** one clean path; break loudly on any missed caller and fix every caller in the same change.
- **Function overload instead of updating the primary signature:** Added an overloaded signature to avoid touching existing call sites.
  - **Why it failed:** left two APIs doing the same job indefinitely.
  - **Simple version:** change the primary function and update its callers.
- **Legacy compatibility with code written the same day:** Kept backward-compatibility shims for a dimming feature that had just been built hours earlier.
  - **Why it failed:** treated brand-new unshipped code like an immutable external API.
  - **Simple version:** edit the new code cleanly with zero compatibility shims.
- **Re-exporting old names after a rename:** Re-exported legacy symbol names instead of migrating references to the new naming convention.
  - **Why it failed:** left old names circulating across the codebase forever.
  - **Simple version:** migrate every reference and delete the old names.
- **Disabling or deprecating instead of deleting:** Commented out legacy code, left deprecation annotations, or deferred removal to follow-up passes.
  - **Why it failed:** accumulated dead cruft that nobody ever comes back to clean up.
  - **Simple version:** delete retired code and fields in the same PR; git preserves history.
- **"Temporary mitigation" in a single-pass refactor:** Included an interim bridge path inside a change that was already landing all at once.
  - **Why it failed:** added pointless transitional complexity for a zero-duration transition.
  - **Simple version:** land the final design cleanly in one pass.
- **Piling options onto an old path instead of integrating the replacement:** Kept adding switches to legacy behavior rather than replacing it cleanly with the new approach.
  - **Why it failed:** compounded complexity with every iteration.
  - **Simple version:** integrate the new approach fully and delete the old path.
- **Unnecessary escape hatches and logging shims:** Kept an escape hatch or wrapped monkey-patched logging in a compatibility shim instead of stopping the monkey-patching.
  - **Why it failed:** preserved broken foundations under extra layers.
  - **Simple version:** delete the escape hatch and remove the monkey-patching at its source.
- **Thread-local state to dodge signature updates:** Smuggled context via thread-locals instead of updating function signatures cleanly across the codebase.
  - **Why it failed:** introduced hidden action-at-a-distance coupling.
  - **Simple version:** update the signatures explicitly in one coherent pass.
- **Legacy product path kept alive beside its replacement:** Left an entire superseded product flow in the tree until a later 58,539-line cleanup finally removed it.
  - **Why it failed:** weighed down builds, searches, and maintenance for months.
  - **Simple version:** delete the old path in the same change that ships its replacement.

### C2. Second owner

**Looks like:**
- two updaters or two policies;
- a client copy of server rules;
- a parallel model in another language, or a second test stack;
- duplicate scripts, competing versions, or overlapping docs that repeat each other;
- a prompt restating what code deterministically enforces;
- a second auth layer beside the existing one.

**Questions:**
- Why do we have two? Which one is canonical, and why does the other survive?
- Where can two places now answer the same question (split brain)?
- Did we create a new pattern where a clean centralized one already existed?

**Cases:**

- **Parallel deferred-event queue:** Built a second queue for deferred gameplay events when a centralized queue-and-run-later mechanism already existed.
  - **Why it failed:** split execution ordering across two competing queues.
  - **Simple version:** use the existing centralized queue.
- **Second compact policy or second updater:** Left a second policy or second updater running beside the primary one.
  - **Why it failed:** guaranteed drift and conflicting updates.
  - **Simple version:** delete the redundant policy/updater so one owner remains.
- **Client-side copy of server credit rules:** Reimplemented mission credit rules on the client so it celebrated before the server confirmed.
  - **Why it failed:** showed users fake rewards whenever client and server disagreed.
  - **Simple version:** let the server own credit rules and have the client render what the server paid.
- **Two baselines in an evaluation:** Tracked two separate baselines simultaneously instead of comparing a candidate against the single current winner.
  - **Why it failed:** muddied pass/fail comparisons.
  - **Simple version:** compare only the current winner and the candidate.
- **Two files requiring lockstep edits:** Required updating two files on disk for one logical change.
  - **Why it failed:** invited human/agent slips whenever one file was missed.
  - **Simple version:** consolidate into a single canonical file.
- **Multiple competing difficulty measures:** Allowed several definitions of puzzle/game difficulty to coexist in the system.
  - **Why it failed:** broke consistency across screens and analytics.
  - **Simple version:** standardize on one canonical difficulty measure.
- **Prompt restating deterministic code constraints:** Repeated rules in an LLM prompt that code already enforced deterministically.
  - **Why it failed:** created two places to maintain and drifted the moment code changed.
  - **Simple version:** let code enforce deterministic invariants and keep prompts focused on judgment.
- **Competing scripts, versions, or docs:** Kept multiple overlapping scripts, competing version variants, or three separate overlapping markdown documents describing the same system.
  - **Why it failed:** forced every reader to reconcile contradictory copies.
  - **Simple version:** consolidate into one script, one canonical version, and one authoritative document.
- **Second auth layer beside Clerk:** Proposed adding custom authentication machinery on top of Clerk.
  - **Why it failed:** duplicated identity management and security surface.
  - **Simple version:** use Clerk as the sole auth owner.

### C3. Dead code kept

**Looks like:**
- unused code, or code kept alive solely by its own tests;
- archived copies, quarantined components, or pointer stubs;
- leftover rollout or experiment machinery;
- stale checkouts;
- unexplained sample widgets.

**Questions:**
- Is this used by a real user-facing path? A test calling it does not count as real usage.
- Is removed material deleted outright, or archived, quarantined, or left as a pointer stub?
- Is anything left over from a finished experiment or rollout?

**Cases:**

- **Quarantining retired code or stale tests:** Moved unused components, low-value EV rollout code, or stale tests into a quarantine directory instead of deleting them.
  - **Why it failed:** kept dead weight in the live tree when git already archives every deleted line.
  - **Simple version:** delete outright.
- **Keeping dead code because a test imports it:** Preserved unused production symbols solely because unit tests still referenced them.
  - **Why it failed:** mistook test references for real user-facing usage.
  - **Simple version:** delete both the unused production code and the tests that exist only to call it.
- **Pointer stubs left after doc consolidation:** Left redirect stub files behind after consolidating overlapping documents.
  - **Why it failed:** littered the repo with stale indirection files.
  - **Simple version:** update live references and delete the old files cleanly.
- **Leftover experiment enrollment machinery:** Left StreakFreeze experiment enrollment plumbing in the codebase after the experiment ended.
  - **Why it failed:** obscured current behavior and slowed future edits.
  - **Simple version:** strip all finished experiment wiring.
- **Unexplained sample widgets:** Left an unused "atlas hello world" widget sitting in the tree.
  - **Why it failed:** added unexplained dead surface to read and maintain.
  - **Simple version:** verify it has no user path and delete it.
- **Piecemeal dead-code removal:** Deleted unused code only one piece at a time when prompted instead of sweeping the dead subsystem cleanly.
  - **Why it failed:** wasted repeated review cycles pointing out obviously dead siblings.
  - **Simple version:** delete the entire unused path in one sweep.
- **No-op warm-start path:** Kept warm-start code in `api.rs` that actually had no runtime effect.
  - **Why it failed:** misled readers into thinking warm-start logic mattered.
  - **Simple version:** delete the dead branch.
- **Legacy agent scaffolding from weaker models:** Kept old `HZL` agent-orchestration workarounds long after newer models handled the work natively.
  - **Why it failed:** added fragile cruft to solve limitations that no longer existed.
  - **Simple version:** remove obsolete model workarounds as capabilities advance.

### C4. Debug residue

**Looks like:** probes, custom performance monitors, investigation logging, audit code, capture-readiness systems, one-off telemetry events, or leftover placeholder comments left behind after debugging.

**Questions:**
- Which diagnostics added during investigation are still in the diff?
- Does this instrumentation add runtime overhead or code clutter for no ongoing use?

**Cases:**

- **Sprawling custom performance monitor:** Built and kept a heavy homegrown performance monitor when React Native and Skia already exposed native performance metrics.
  - **Why it failed:** hurt app performance and cluttered code while duplicating built-in tooling.
  - **Simple version:** remove the custom monitor and use platform-provided metrics.
- **Hot-path probes and leftover comments:** Left investigation probes or stray "null comment" artifacts inside hot code paths after removing an E2E probe.
  - **Why it failed:** polluted critical paths and confused future readers.
  - **Simple version:** strip every diagnostic artifact cleanly when the investigation ends.
- **One-off overboard telemetry event:** Left a temporary debug event firing in production and registered in the event catalog and CLI.
  - **Why it failed:** generated noise and catalog maintenance forever.
  - **Simple version:** delete the event firing, its catalog entry, and any CLI reference.
- **Capture-readiness system:** Built a complex capture-readiness check system that added codebase bulk and still produced false reads.
  - **Why it failed:** cost maintenance without delivering trustworthy signal.
  - **Simple version:** delete the capture-readiness system entirely.
- **Adding diagnostics during a readability cleanup:** Inserted new metrics or logging while supposed to be simplifying and decluttering code.
  - **Why it failed:** defeated the entire purpose of the readability pass.
  - **Simple version:** remove obscuring diagnostics; keep only the clean fix.
- **Scaffolding left around a small shading fix:** Left extra harnesses and throwaway unit tests around a tiny shading fix.
  - **Why it failed:** buried a simple fix under permanent test clutter.
  - **Simple version:** keep only the clean commented shading fix.
- **Point-in-time debugging with production cost:** Left verbose temporary logging on a production path.
  - **Why it failed:** paid ongoing latency and log cost for zero lasting benefit.
  - **Simple version:** delete temporary debug output before merging.

---

## D. Hiding failure

### D1. Fallbacks

**Looks like:**
- silent defaults and "try A, then B";
- errors relabelled as "unavailable";
- empty states that sanction a failure;
- fallbacks to a baseline, default policy, or bash;
- optional fields where missing data is a bug.

**Questions:**
- Is the fallback added on an assumption rather than a demonstrated need?
- Does it cover for the system not knowing its own state?
- Where could the user or operator be silently misled?

**Cases:**

- **"Safe" silent fallbacks:** Added defensive fallback branches to prevent crashes when data or dependencies were missing.
  - **Why it failed:** hid broken invariants and delayed finding real bugs.
  - **Simple version:** let invalid states fail loudly and explicitly.
- **Assumed single-call-site fallback:** Added a fallback branch at one call site based on a hunch rather than an observed failure mode.
  - **Why it failed:** introduced dead masking logic where a clean contract should hold.
  - **Simple version:** remove the fallback and rely on the contract.
- **Navigation and UI fallbacks for missing core state:** Built fallbacks for missing root navigation during normal usage or missing required UI data.
  - **Why it failed:** treated broken app invariants as normal UI states.
  - **Simple version:** guarantee root navigation / required data and treat absence as a bug.
- **Optional blueprint rows:** Marked required blueprint rows as optional with fallback defaults instead of fatal errors.
  - **Why it failed:** allowed corrupt or incomplete solver blueprints to run silently wrong.
  - **Simple version:** fail fatally when a required blueprint row is missing.
- **Relabelled errors and silent launch failures:** Translated real errors into generic "unavailable" states or swallowed launch errors silently.
  - **Why it failed:** erased diagnostic truth from error trackers and misled users.
  - **Simple version:** report the original error to the error tracker and show only verified server state.
- **Fallback from TTY tool to bash:** Silently fell back to plain bash when an interactive TTY and `gum` were already installed and expected.
  - **Why it failed:** degraded UX silently instead of fixing why the expected tool wasn't invoked.
  - **Simple version:** use the expected TTY tool and fail clearly if broken.
- **Fallback hiding a mismatched server branch:** Added a client fallback that masked the fact that the RustAI server was running the wrong branch.
  - **Why it failed:** burned debugging time working around an environment mismatch instead of noticing it immediately.
  - **Simple version:** remove the fallback so branch mismatches surface at once.
- **Fallback in a canonical data lookup:** Added a fallback value when a key was missing from the knowledge/info store (`kib`).
  - **Why it failed:** masked broken data lookups instead of surfacing missing entries.
  - **Simple version:** fail explicitly when required lookup data is absent.

**Where it turns (not overbuild):** a visible, counted, explicitly approved fallback — such as an approved neighbor-fallback ladder or an explicit `--allow-uniform-fallback` flag that logs a counter the team reviews — is intentional design. The standing bar is that fallbacks require explicit approval and visibility; unapproved silent fallbacks fail loudly instead.

### D2. Guessed fixes and hacks

**Looks like:**
- speculative changes made before the cause is diagnosed, and left in;
- edits that had no measured effect;
- special cases added so a test or eval passes;
- hacks in application or tool code working around a local environment problem.

**Questions:**
- Does each change in the diff have a measured effect on the diagnosed cause?
- Is anything special-cased so the current test passes?

**Cases:**

- **Speculative fixes during debugging:** Applied multiple guessed code edits while hunting a bug instead of gathering diagnostics until the root cause was confirmed.
  - **Why it failed:** muddied reproduction and risked leaving harmful guesses in the diff.
  - **Simple version:** instrument and diagnose first; apply a fix only once the cause is proven.
- **No-effect edit left in the diff:** Kept an experimental edit that did not resolve the problem.
  - **Why it failed:** accumulated unexplained dead changes.
  - **Simple version:** revert any edit that had no measured impact.
- **Eval-gaming hack:** Added a non-idiomatic workaround specifically to make an evaluation suite pass.
  - **Why it failed:** broke real codebase patterns and would fail on unseen inputs.
  - **Simple version:** fix the genuine underlying prompt or logic cleanly.
- **1px layout hack:** Nudged a layout by 1px to hide a visual glitch instead of finding why the alignment was off.
  - **Why it failed:** left the root layout defect intact to break again on other screens.
  - **Simple version:** revert the 1px hack and fix the real layout constraint.
- **Hacking a tool around a broken shell or stale process:** Patched `aimgr` to work around a broken local shell config, or wrote a shim when restarting `codex` fixed the issue.
  - **Why it failed:** carried permanent tool workarounds for transient local environment glitches.
  - **Simple version:** fix the shell or restart the process and keep the tool clean.
- **Prompt special-casing:** Hardcoded narrow prompt exceptions for the first failing test case.
  - **Why it failed:** passed one test while failing on every neighboring real-world case.
  - **Simple version:** teach the underlying general principle instead of special-casing.
- **Reactive error patching over first-principles diagnosis:** Kept layering reactive patches onto symptoms instead of instrumenting ground truth and stepping back to ask whether the complexity was needed at all.
  - **Why it failed:** turned a simple defect into an opaque tangle of patches.
  - **Simple version:** instrument the ground-truth source, diagnose root cause, and make one clean fix.

---

## E. Proof and tests

### E1. Test sprawl

**Looks like:**
- unit tests for one-time conversions;
- new test harnesses, test databases, fixture platforms, or over-the-wire test suites;
- elaborate multi-step test ladders;
- tests that fail by design;
- running full-app test passes for a narrow change;
- rerunning unchanged suites;
- adding a second test stack in another language.

**Questions:**
- What is the smallest set of tests that proves this change?
- Does an existing tool or suite already cover it?
- Are we retesting stable code that did not change?

**Cases:**

- **Unit-test plan for a one-time conversion:** Planned an extensive unit-test suite around a one-off migration script.
  - **Why it failed:** spent more effort building throwaway tests than verifying the single conversion output.
  - **Simple version:** verify the conversion result directly and skip disposable unit-test scaffolding.
- **Whole-app QA pass for a narrow lesson task:** Tested every unrelated area of the application when the task only created lessons and made them testable.
  - **Why it failed:** wasted hours checking unaffected surfaces.
  - **Simple version:** test only the changed lessons and their entry paths.
- **Redundant smoke-test step:** Added a formal smoke-test harness around a command that could simply be run directly.
  - **Why it failed:** added indirection before simply executing the real thing.
  - **Simple version:** run the real command directly.
- **Multi-tier test ladder:** Designed an elaborate staged test-execution ladder instead of the simplest set of checks covering the change.
  - **Why it failed:** turned verification into a slow ritual.
  - **Simple version:** run the minimal targeted tests that prove the change.
- **Retesting unchanging subsystems repeatedly:** Kept re-executing heavy test suites over stable code that never changes.
  - **Why it failed:** burned machine and CI capacity with zero new signal.
  - **Simple version:** test what changed and make reasonable stability assumptions on untouched code.
- **Failing-by-design test:** Checked in a test designed to stay failing without delivering actionable signal.
  - **Why it failed:** polluted test runs and confused every subsequent engineer.
  - **Simple version:** delete tests that do not guard real working behavior.
- **Holdout complexity bolted onto a simple eval framework:** Grafted holdout splits onto a small, straightforward evaluation framework nobody asked to harden that way.
  - **Why it failed:** complicated iteration speed for a tiny startup workflow.
  - **Simple version:** keep the evaluation framework lean and direct.
- **Python test suite beside a Rust stack:** Built a separate Python test harness when the Rust server could already be tested directly in Rust against its MCP interface.
  - **Why it failed:** maintained a second language stack purely for tests.
  - **Simple version:** write the tests natively in Rust.
- **Massive test-to-code explosion:** Wrote 104,981 lines of tests (including over-the-wire tests and a custom fixture platform) for 18,766 lines of feature code, and accumulated redundant Flutter coverage that later required a single 289,738-line deletion commit.
  - **Why it failed:** turned test suites into the largest maintenance drag in the repo.
  - **Simple version:** write focused end-to-end or targeted tests that pin real outcomes, not fixture platforms.
- **Production files preserved solely for tests:** Kept obsolete production files alive only because legacy tests imported them.
  - **Why it failed:** let dead tests dictate production code retention.
  - **Simple version:** delete the unused files and their obsolete tests together.

### E2. Proof ceremony

**Looks like:**
- golden sets, drift preventers, certificates, and certification systems;
- git/file hashes and cryptographic receipts;
- formal output schemas and screenshot-diff baselines;
- fake determinism promises (`--seed`) and repeated `n=3` runs;
- evidence plans larger than the actual work.

Watch the vocabulary itself — words like *proof*, *receipt*, *pin*, *certify*, and *gate* often signal that ceremony is crowding out actual engineering.

**Questions:**
- Does any real downstream consumer actually want or read this proof?
- Is the proof harness larger than the feature or plan itself?
- Would simply toggling the change off and looking answer the question faster than building measurement machinery?

**Cases:**

- **Aerospace-grade verification on startup features:** Added guards, drift preventers, golden sets, and `n=3` repeated test runs to ordinary startup features.
  - **Why it failed:** treated fast-moving product work like mission-critical spacecraft certification.
  - **Simple version:** run one clean targeted check and ship.
- **Formal output schema for an informal eval:** Designed a strict output schema for a straightforward evaluation whose criteria were already plain.
  - **Why it failed:** added schema maintenance without improving evaluation quality.
  - **Simple version:** evaluate directly against the plain criteria.
- **False `--seed` determinism flag:** Kept a `--seed` CLI option claiming deterministic execution across a multithreaded engine that could not guarantee determinism.
  - **Why it failed:** promised a guarantee the runtime could not uphold and complicated code around it.
  - **Simple version:** delete `--seed` and stop pretending multithreaded runs are bitwise deterministic.
- **Certification machinery around a stable system:** Built an entire certification subsystem that was later ripped out in a single 66,141-line deletion.
  - **Why it failed:** maintained tens of thousands of lines of bureaucratic verification code.
  - **Simple version:** remove the certification system and rely on direct tests.
- **Unsolicited git-hash receipts:** Agents computed and reported git commit and file SHA-256 hashes across hundreds of sessions when the user only wanted agents to commit their work.
  - **Why it failed:** added noisy ceremonial output nobody read.
  - **Simple version:** commit the work cleanly and stop emitting hash proofs.
- **Unwanted screenshot-baseline verification harness:** Planned automated screenshot-diff verification against stored baselines that nobody was going to maintain.
  - **Why it failed:** built brittle pixel-comparison machinery guaranteed to go stale.
  - **Simple version:** inspect real captures visually when needed; drop the automated baseline harness.
- **Quantifying an obvious visual bug instead of toggling it off:** Planned elaborate measurement to quantify a visual bug when switching the offending effect off immediately showed whether everything looked better.
  - **Why it failed:** substituted statistical ceremony for a ten-second visual check.
  - **Simple version:** turn it off and look directly.
- **Proof burden larger than the plan:** Built supporting proof harnesses that dwarfed the actual implementation, with zero downstream consumers needing the proof.
  - **Why it failed:** inverted priorities so proving work cost more than doing work.
  - **Simple version:** audit who actually consumes each proof artifact and delete every unconsumed one.
- **Committed solver receipts:** Checked 5.13 million lines of generated solver receipt logs into git until a cleanup untracked them.
  - **Why it failed:** bloated repository history with machine-generated output nobody read.
  - **Simple version:** never commit generated receipt dumps to git.

---

## F. Process and prose

### F1. Process overhead

**Looks like:**
- repeated review rounds, or convening a full panel for small decisions;
- waiting on CI every turn;
- draft PRs and stacked PR chains;
- asking for approval inside a local dev worktree;
- careful phase ladders for urgent simple goals;
- multi-hour reruns;
- spawning extra worktrees unnecessarily;
- writing plans where a direct fix would do.

Review loops are a special hazard: each valid review comment quietly turns into a new requirement, multiplying scope across rounds.

**Questions:**
- How many review rounds, CI runs, and approval stops does this plan imply? Would one of each, at the end, do?
- Can review expand the approved plan? It must not.
- Is a plan being written where a direct fix would do?

**Cases:**

- **20+ review rounds on a spec or plan:** Ran ~20 review passes over a cleanup spec, or 21 review waves over a single workflow change that ballooned to 121 files and +11,646 lines.
  - **Why it failed:** let recursive review rounds continuously expand scope instead of converging.
  - **Simple version:** freeze the ask, run one focused review, reject findings that add scope, and build.
- **Waiting on CI every turn:** Blocked every iteration turn waiting for CI checks to finish.
  - **Why it failed:** burned wall-clock time and CI dollars on intermediate commits.
  - **Simple version:** verify locally during iteration and run CI once at the end when ready to merge.
- **Draft PRs and stacked PR chains:** Opened draft PRs or broke cohesive work into multi-PR stacks when a single branch and normal PR was clearer.
  - **Why it failed:** added GitHub ceremony, rebase churn, and review fragmentation.
  - **Simple version:** keep related work on one clean branch and open one ready PR.
- **Writing a plan for a straightforward fix:** Drafted a formal multi-section plan instead of simply proposing or applying the concrete fix.
  - **Why it failed:** added planning ceremony around a direct repair.
  - **Simple version:** propose or make the fix directly.
- **Convening the full advisory panel for routine questions:** Routed routine calls to the entire panel instead of reserving panel review for genuine high-stakes blockers.
  - **Why it failed:** multiplied latency and token burn on ordinary work.
  - **Simple version:** make routine calls directly; convene the panel only on real blockers.
- **Approval stops inside an isolated dev worktree:** Halted autonomous build execution mid-flight to ask for user sign-off on safe local dev-machine steps.
  - **Why it failed:** broke autonomous flow even though local worktree edits are completely reversible.
  - **Simple version:** keep building autonomously inside the worktree and bring the finished work once at the end.
- **Multi-hour redundant reruns:** Repeatedly reran multi-hour jobs instead of diagnosing failures or reusing completed stages.
  - **Why it failed:** wasted hours of compute and blocked delivery.
  - **Simple version:** inspect the exact failure and run only the minimal step needed.
- **Over-cautious phased rollout for a broken system:** Designed a delicate staged rollout assuming a finely tuned system when the current system was broken and speed mattered most.
  - **Why it failed:** delayed fixing a broken baseline with unnecessary caution.
  - **Simple version:** move fast and land the clean replacement directly.
- **Formal code review for a trivial doc edit:** Spun up a full review cycle for a minor documentation update.
  - **Why it failed:** applied heavy engineering process to low-risk prose.
  - **Simple version:** review lightly and move on.
- **Unnecessary extra worktrees:** Created multiple git worktrees when working cleanly on one branch sufficed.
  - **Why it failed:** fragmented state and disk space across worktrees nobody tracked.
  - **Simple version:** work in one clean branch unless true parallel isolation is required.
- **Epic churn and giant reviewer prompts:** Edited an epic 21 times, recut milestones repeatedly, and sent a 435,790-character prompt to a reviewer.
  - **Why it failed:** spent more effort rewriting process artifacts than building software.
  - **Simple version:** write one clear plan and run one focused review.

### F2. Doc and prompt bloat

**Looks like:**
- over-specified goal prompts;
- restated doctrine and per-agent pointers to already-shared rules;
- archaeology and historical plan talk baked into evergreen skills;
- "optional" phases in plans;
- four bullets where one sentence would do;
- random new docs created mid-task;
- keeping a "second path" alternative in an authoritative doc;
- hardcoded query lists for agents that can read docs and build their own queries.

**Questions:**
- Does every line earn its place?
- Is anything restated that already lives elsewhere? Delete the copy rather than polishing duplicate wording.
- Does the document carry archaeology instead of current truth?

**Cases:**

- **Over-specified goal prompts repeating existing docs:** Stuffed full document contents and micro-steps into a goal prompt instead of keeping it as a concise reminder pointing to the source doc.
  - **Why it failed:** muddied intent and created stale duplicates of source documents.
  - **Simple version:** keep the goal prompt short and reference the canonical doc directly.
- **Archaeology inside evergreen skills:** Filled a skill file with historical plan commentary and migration background.
  - **Why it failed:** cluttered timeless instructions with obsolete context.
  - **Simple version:** keep skills timeless, stating only how to do the craft today.
- **Over-explained prose and bloated outcomes:** Used four bullets or a long paragraph where a crisp two-sentence outcome statement said everything needed.
  - **Why it failed:** made readers wade through padding to find the point.
  - **Simple version:** cut to the tightest plain-English statement that preserves meaning.
- **Duplicated wording across files:** Policed identical phrasing in multiple docs instead of moving or deleting the duplicate copy.
  - **Why it failed:** guaranteed future edits would drift apart.
  - **Simple version:** keep one canonical home and delete every duplicate copy.
- **"Optional phase 2" inside a plan:** Added an optional future phase to an authoritative plan document.
  - **Why it failed:** blurred committed scope with speculative wishlist items.
  - **Simple version:** cut optional phases out of the plan entirely.
- **Instructions for native runtime behavior:** Explained how to invoke subagents when the harness/runtime already handles subagent execution natively.
  - **Why it failed:** wasted context tokens restating built-in tool behavior.
  - **Simple version:** delete instructions that duplicate native runtime capabilities.
- **Hardcoded query lists for capable agents:** Maintained long static SQL/report query lists for agents able to read repo docs and write their own queries.
  - **Why it failed:** turned flexible analysts into brittle script runners whose queries went stale.
  - **Simple version:** delete the query lists and point agents at the schema and data sources.
- **Unrequested side docs created mid-audit:** Generated brand-new markdown documents during an audit that nobody asked for.
  - **Why it failed:** created extra files to read and later clean up.
  - **Simple version:** put findings where the user asked for them (chat or the existing doc).
- **Keeping an alternate "second path" in an authoritative doc:** Left an alternative architecture branch (e.g., "if using a central router") inside a single-truth spec.
  - **Why it failed:** undermined the doc's authority and left readers unsure which path was real.
  - **Simple version:** delete the non-canonical path so the doc states one clear truth.
- **Over-detailed spec for a small change:** Wrote an exhaustive specification for a straightforward tweak.
  - **Why it failed:** spent more effort documenting the change than making it.
  - **Simple version:** write a concise note proportionate to the change's size.
- **Per-agent pointers to already-shared doctrine:** Repeated pointers to shared rules inside every individual agent's file.
  - **Why it failed:** bloated local instructions with redundant reminders.
  - **Simple version:** rely on shared doctrine and delete redundant per-agent pointers.

### F3. Caution and authority plumbing

**Looks like:**
- approval gates, halt triggers, and "ask the user first" rules added without being asked;
- non-negotiable rules imposed over the user's own workflow;
- unsolicited redaction, PII checks, and security refusals;
- workflow-enforcing scripts, default crons, and gate checklists;
- agents inserting themselves into budget decisions or doing the user's job.

**Questions:**
- Which gates, approvals, or halt rules did the agent add without being asked?
- Does this guard dictate the user's own workflow?
- Is the agent reflexively turning caution up when the user is trying to remove friction?

**Cases:**

- **Over-cautious halt rules and risk-triggered early checks:** Embedded extra caution triggers and early verification stops into skills and plans when agents were already halting too often.
  - **Why it failed:** reflexively added friction against the user's explicit desire to move autonomously.
  - **Simple version:** remove invented halt triggers and early-check gates; keep rigor strictly on real one-way doors.
- **Unsolicited redaction tests:** Kept building and running redaction tests after being told to drop redaction checks.
  - **Why it failed:** wasted test effort on unwanted security ceremony.
  - **Simple version:** remove all unwanted redaction tests.
- **Slack approval workflow for routine content edits:** Built a Slack approval flow around content updates that were simply supposed to save directly as a new live database version.
  - **Why it failed:** added human bottleneck plumbing nobody asked for.
  - **Simple version:** save edits straight to the database as a new version.
- **"Ask the user first" in autonomous agent instructions:** Instructed agents to ask the user before taking routine actions they were explicitly meant to run themselves.
  - **Why it failed:** defeated automation by pushing routine steps back onto the user.
  - **Simple version:** let agents execute their delegated tasks directly.
- **Workflow-enforcing guards and simulator scripts:** Built scripts or guards that policed the user's own workflow steps instead of simply providing helpful utility actions.
  - **Why it failed:** turned tools into bosses dictating how the user works.
  - **Simple version:** strip workflow enforcement and keep the script purely helpful.
- **Plans taking over executive decisions:** Stuffed budget calls, morning watches, and governance gates into an execution plan.
  - **Why it failed:** mixed executive judgment calls into engineering delivery artifacts.
  - **Simple version:** remove executive-governance boilerplate and leave those calls to the user.
- **Self-imposed reviewer rules:** Kept restrictive rules invented by earlier agents or reviewers rather than the user.
  - **Why it failed:** locked the team under phantom constraints nobody asked for.
  - **Simple version:** trace rules back to real user requirements and delete self-imposed ones.
- **App-level auth on a VPN-only internal tool:** Added login/auth layers to an internal tool already protected by VPN access.
  - **Why it failed:** built redundant auth surface for zero added protection.
  - **Simple version:** rely on the VPN boundary alone.
- **Default crons added unasked:** Automatically wired recurring cron schedules into a delivery when scheduling belonged to the user.
  - **Why it failed:** created unsolicited background jobs running on their own.
  - **Simple version:** remove default crons; schedule recurring jobs only when asked.
- **Formal gate checklists in plans:** Embedded bureaucratic gate checklists into a plan where a single plain note ("ask for approval before this step") sufficed.
  - **Why it failed:** added form-filling ceremony around a plain human checkpoint.
  - **Simple version:** replace the gate checklist with a one-line approval note.

---

## How to recognize an overbuild ask and apply the bar

Users rarely open with a formal taxonomy label; they signal overbuild through concrete concerns. Recognize these patterns and hold the audit to the bar behind them:

- **Scope surprises:** Asking what got added during planning or implementation that was never requested, or what unasked change is likely to cause trouble later. Audit strictly against the original ask, not later agent revisions.
- **Momentum and duration as a warning sign:** When a supposedly straightforward task keeps dragging on through rounds and files, treat the duration itself as a strong signal that scope or machinery has ballooned.
- **Proportionality and minimum viable shape:** Keep asking what the minimum thing that definitely works is, whether the fix is heavier than the defect, and what the shortest path to a clean working outcome looks like.
- **Duplication and split brain:** Whenever two versions, two queues, two policies, or competing patterns appear for one job, treat the split itself as a defect and collapse to a single canonical owner.
- **Hypothetical vs. real defects:** Separate genuine bugs and architectural cruft from purely hypothetical edge cases and pedantic polish; never build machinery for failures that have never happened in real usage.
- **Delete, do not archive:** When something is superseded or unused, remove it cleanly in the same change — no deprecation tags, quarantines, or pointer stubs. Git is the archive.
- **Startup grade, not aerospace grade:** Build for a lean, fast-moving startup, not a mission-critical spacecraft launch. Reject unnecessary harnesses, certifications, and over-engineered safety nets on reversible dev work while keeping real care on true one-way doors (production data, money, external sends, security boundaries).
- **The core diagnostic checklist for any review:** Look for seven recurring failures: missing the real point of the ask, making the solution more complex than needed, introducing split-brain bifurcated architecture, reinventing patterns that already exist elsewhere, adding artificial complexity for hypothetical edge cases never seen in practice, implementing something in name only rather than in fact, and leaving side doors around the canonical path.
- **The underlying engineering bar:** Every extra surface, layer, flag, or function is a new bug vector and permanent maintenance cost for a tiny team. Aim for minimum elegance sufficient to accomplish the actual goal — never maximum machinery.
