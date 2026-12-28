# Agent Orchestration Policy

Use this policy whenever a skill or repository instruction asks an agent to
create, resume, replace, or coordinate another model agent. The calling skill
owns the workflow and role; this file owns the shared meaning of transport,
starting context and brief authority, continuation, isolation, topology, and
return evidence.

Do not copy this policy into every skill. Read it, keep the skill-specific role
contract local, and make the dispatch choices below explicit where the work is
actually launched.

## Define the dispatch before launching

Every child should have seven clear properties:

1. **Role** — the bounded job and the decision or files it owns.
2. **Transport** — active-host native child, host-native background child, or
   external runtime process/session.
3. **Starting context and brief authority** — clean, bounded recent context, or
   full parent context, plus which inputs are binding authority versus
   challengeable evidence or caller hypotheses.
4. **Continuation** — new child, exact-child resume, or fresh replacement.
5. **Isolation and capabilities** — read/write scope, tools, permissions,
   filesystem/worktree behavior, and any device or browser access.
6. **Topology** — who launches external agents, how independent scopes divide,
   and who integrates the results.
7. **Return contract** — the evidence the parent needs to accept, repair, or
   reject the work.

These are reasoning prompts, not a form to serialize. State them in the
smallest useful place: the workflow contract, child prompt, or dispatch note.

## Choose transport for the benefit it provides

Prefer a native child of the active host for ordinary same-host work when that
child can do the job. Native children let the host coordinate its own threads,
permissions, session lifecycle, and concurrency without multiplying unrelated
top-level runtimes. This preference applies to both implementation and review;
it is not a rule that every task needs a child.

An external process or session remains a valid lane when it provides a concrete
benefit the native child does not: a different provider, a load-bearing exact
model or profile, lifecycle beyond the parent turn, a durable resumable session,
worktree or process isolation, a required automation surface, or a particular
structured receipt. Those examples are recognition aids, not a closed
allowlist. Explain the benefit and weigh it against the extra process,
integration, and shared-state cost.

Independent same-provider Codex processes can be materially more expensive
than native Codex children. They create separate operating-system processes and
may contend on Codex's shared SQLite/WAL state; on some hosts this has caused
system-wide stalls. Treat that as a real cost when choosing transport and
fanout, especially when several external Codex sessions already exist. It is
not a prohibition, approval gate, or fixed process-count limit: one external
Codex session can still be the right choice when its concrete benefit is worth
the cost.

Honor an explicit user request for a provider, model, profile, durable session,
or external consultation. When the request names a desired outcome such as
"another reviewer" rather than a transport, choose transport under this
policy.

Do not claim that a native child uses a requested model, permission set,
background lifecycle, or worktree unless the current host exposes and confirms
that capability. Inspect the active tool surface. If a load-bearing capability
is unavailable natively, use the appropriate external or background lane and
say what it buys.

External Codex and Claude execution sessions launch through AIMgr. Only a
parent running inside Prime shares its single AIMgr
binding with native children: avoid long model-pinned Codex work there and
rotate the root with `aim prime resume <session> --rotate`. Codex and Claude
Code parents remain their own runtimes even when AIMgr launched them.

## Default dispatch

This holds for every parent model, in every host. A role in the table below keeps
its family and session boundary.

When the user names no model, choose the child's model and thinking level with
the `model-routing` skill and pass both. A
child left unset takes the parent's, and those were set for the parent's job, so
leaving them out is a choice nobody made. If this host cannot start a native child
at all, say so, then either do the work in the parent or take an external lane; do
not open an external lane merely to have a worker when a native child exists.

A model or level the user names for a run stands, and `model-routing` fills in the
other one. A pin in a workflow stands only while the reason beside it holds, as
`model-routing` says under "Whose pick wins". An explicit level must be one that
model supports. A transport or reviewer the user names needs no justification.

This covers every role, including review. `model-routing` says which reviews need
another maker's eye.

## Role routing: collapse on the same model, hand off on a different one

Skills name a role, such as the copy author or the independent reviewer, and
this table says which model plays it. When the user changes models, change the
row here, not every skill that uses the role. A model the user names for a run
still wins over the table for that run.

| Role | Model and effort | Session boundary |
|---|---|---|
| Lesson copy author (Lesson Studio) | A Claude model, level by `$model-routing` | Must be a Claude model (owner direction, 2026-09-14: copy goes to Claude models) |
| Independent lesson reviewer (Lesson Studio) | `$model-routing` | Always a clean session |
| Charter-lane lesson author (Lesson Studio) | `$model-routing` | As the lane defines |
| Puzzle final independent reviewer (Poker Skill) | `$model-routing` | Always a clean session |
| Website copy verdict: the copy gate's cold read (Poker Skill) | A Claude model, level by `$model-routing` | Always a clean session; must be a Claude model (owner direction, 2026-09-14: copy goes to Claude models) |
| Website page cold reader (Poker Skill) | `$model-routing` | Always a clean session |
| Adversarial post-build reviewer | `$model-routing` | Always a clean session |
| Plan reviewer before dispatch | `$model-routing` | Always a clean session |
| Hill-climb roles: plan-checker, build-checker, critic, reader, meta-analyst, strategist, auditor, scout (`hill-climb`) | `$model-routing` | Always a clean session |
| Replay-review workers (Poker Skill) | `$model-routing` | As the skill defines |

Codex roles take their model and level from `$model-routing`.

Decide the session boundary for each role when it comes up, not once for the
whole workflow:

- **Same model and level as the current session, no reason for a clean context:
  keep going here.** The session that already holds the context does the role
  itself and loads that role's skill. Starting a new agent that rereads the
  same instructions, skills and artifacts costs time and loses nuance for no
  gain.
- **Different model or level: hand off.** Start a session on the routed setting: a native
  child when the host can run that model, otherwise an external session
  through AIMgr.
- **Same model, but the clean context is the point: hand off to a clean native
  child.** That covers independence (a reviewer who did not write the work),
  blindness (anti-anchoring stages and cold reads), context that would
  overflow, and parallel scopes. An external session adds nothing here unless
  the host cannot run the model or effort.

When a routed effort cannot be set on a native child, say so and use the
nearest lane that honors it, or accept the inherited level and name it in the
receipt.

## Codex model preference

Applies when a model is being chosen for a child that will run under Codex: an
external Codex lane from any host, or a native child of a Codex parent. On any other
host, resolve a Codex id against that host's live catalog and do not assume it is
present.

`model-routing` chooses for helpers, including one the user asked for by family
alone. Bare `sol` means the newest Sol, and `astra` the newest Astra. Preserve a
version and reasoning effort the user names for a run, and a pin with its reason
beside it. None of this silently changes the model of an existing session.

## Pin the model and thinking level

Which model and thinking level a helper should run on is the `model-routing`
skill's question, judged by how soon the parent has an answer it can act on
rather than by what the child bills. This section is about making that choice
hold.

A native child told nothing takes the parent's model and thinking level. That
inheritance is the whole cost question. An unpinned native child runs the
parent's model on whatever you gave it, so bulk reading and long implementation
turns land on the most expensive model in the run. A child pinned to a cheaper
model bills that model instead. Neither outcome is a property of "native" — it
is a property of whether the dispatch stated the profile.

So state the child's model and thinking level at dispatch the same way you state
its starting context. A fork is the exception, because it takes the parent's
model and level and can't be lowered: choosing a fork is choosing to pay the
parent's rate. Treat "cheap worker" as a profile you resolve rather than a
transport you pick.
Hosts differ in what they will accept: some take both values as spawn arguments,
some take the model at the call site but the thinking level only in a stored agent
definition, and some accept only aliases where you expected a full model id.

Check three things before you rely on a pin:

- **Reach.** Is the model you want in this host's native child catalog at all?
  Cross-provider reach is a per-installation fact, not a vendor fact — some
  hosts constrain a child to the parent's provider, and some only gate on which
  providers that installation is authenticated for.
- **Grip.** Can this host set the thinking level as well as the model? A pinned
  model with an inherited thinking level is a half-pin.
- **Durability.** Does the pin survive the continuation pattern the work needs?
  A pin that holds for one turn but silently reverts to the parent's profile on
  a later resume is worse than no pin, because nothing announces the change.

When a pin cannot be made or cannot be trusted, that is a concrete benefit the
external lane provides, and it should be named as such. See
`native-child-capabilities.md` for the current per-host facts and their known
sharp edges; verify a capability against the live tool schema before promising
it.

## Choose starting context deliberately

**Clean context** is the default for independent work. Give the child the goal,
artifact paths, constraints, and acceptance evidence it needs, then let it read
source truth. Clean context reduces inherited framing and is especially useful
for critics, repository mapping, and workers whose durable plan or log already
contains their inputs.

**Bounded context** is appropriate when a child needs a few recent chat-only
decisions but not the whole conversation. Include only the relevant recent
turns or restate those decisions in the child brief. Do not use a full fork as
a substitute for writing down a small load-bearing fact.

**Full parent context** is appropriate only when the task genuinely depends on
the conversation as a whole. A full fork carries the parent's framing,
assumptions, and persuasive completion story as well as useful facts; it is
usually the wrong default for an independent critic.

### Preserve independent judgment in the brief

A clean child has no inherited conversation, but a leading brief can still
carry the caller's framing. Before the first model-agent dispatch, and before a
follow-up materially changes the goal, authority, scope, theory, or success
bar, apply `$prompt-authoring` to the actual populated child brief. Applying it
only to a reusable template is insufficient. For an exact same-role resume,
audit the new delta instead of rebuilding the whole prompt. Preserve an exact
verbatim relay when the user explicitly requests one.

Build the brief from the user's goal, source artifacts, verified facts,
binding decisions and constraints, assigned scope, and return contract. Do not
silently turn the parent's diagnosis, preferred solution, or chosen evidence
path into task truth. When a parent belief is materially useful, expose it as a
non-binding hypothesis with its evidence or provenance and let the child reject
it. Omit it when an unanchored cold read is the point.

An authoritative checklist may define completion without defining the only
investigation, reasoning, or implementation path. If finite checks are the
whole role, report the result as scoped verification rather than broad
independent review. Keep parent-only transport rationale, session bookkeeping,
and receipt metadata out of the child brief unless they change the child's
capabilities, continuity, or work.

For a consultation with GPT-6 Astra Pro, or an audit brief under
`$delegated-implementation`, the family shapes and anti-patterns in
[the consultation templates](https://github.com/aelaguiz/arch_skill/blob/main/skills/chatgpt-web/references/consultation-templates.md) apply on top of this
section: the user's voice, sources attached whole, no verdict token, cap,
fence, or commit SHA, and the caller watches for the answer. A lane the user
selected for a strict verdict keeps its footer.

Recognition test: could the child reject the parent's theory and still satisfy
the authoritative task? If not, either the theory is genuinely binding or the
brief is overconstrained.

Use these terms consistently. "Fresh" means a new clean child unless the
workflow explicitly says otherwise. "Fork" must say whether it is bounded or
full. Context inheritance does not imply filesystem, permission, or process
isolation.

## Map context to the active host

In Codex native multi-agent dispatch, set `fork_turns` explicitly:

- `"none"` starts a clean child;
- a positive count such as `"2"` carries bounded recent turns;
- `"all"` carries the full available conversation.

Do not omit `fork_turns` and assume the child is clean; hosts and tool versions
may default omitted context differently. A full Codex fork is a host-prepared
child context, not a promise of a byte-for-byte transcript clone. It may also
constrain child model overrides, so inspect the current tool schema before
promising a different native child model.

When Codex exposes its native collaboration tools, `spawn_agent` creates the
role and returns its durable target handle. Preserve that handle. Use
`followup_task` to give the same role another turn (including when it is idle),
and `send_message` for information that should reach a currently running role
without independently starting a turn. A new `spawn_agent` is a replacement,
not a resume. Tool names can evolve, so use the active schema rather than
shelling out merely to imitate these semantics.

In Claude Code, distinguish several native mechanisms:

- a named or custom subagent normally starts clean and receives its task brief;
- an explicit conversation fork carries the parent conversation;
- a skill declared with `context: fork` runs in an isolated clean subagent
  context and is not shorthand for full conversation inheritance;
- an existing subagent can receive follow-up work through its exact handle;
- a background agent is the native durable lane when work must outlive the
  immediate foreground turn;
- an agent team is for work that benefits from direct peer coordination, not
  ordinary parent-mediated fanout.

In Prime Agent, a native child is always clean — there is no fork primitive, so
a load-bearing recent decision has to be written into the child's brief. Model
and thinking level are ordinary spawn arguments, and the child's reach is
whatever that installation is authenticated for rather than the parent's own
provider. Depth is limited: at the default setting a child cannot create
children of its own, so give a Prime child work it can finish without fanning
out unless the host was deliberately configured otherwise.

In the Antigravity CLI (`agy`), a native child is an `invoke_subagent` launch
and always starts clean from its type's system prompt and the prompt you write.
`Model: inherit` is the default dispatch for a Gemini parent. The other values
are Gemini tiers, not model ids, and there is no effort setting, so a pinned
exact model or effort needs the external lane. Give an editful child
`Workspace: branch` or `share` when it needs its own checkout. Continue the same
child with `send_message` to its conversation id.

Other hosts may expose different primitives. Preserve the clean, bounded, and
full distinction even when the exact syntax differs, and read
`native-child-capabilities.md` when a choice turns on what the active host can
actually pin.

## Continue the role, not merely the process

Resume the exact child when the same role is continuing its own work: an
implementer repairing accepted findings, a planner revising its plan, or a
participant answering a bounded follow-up in an ongoing dialogue. Give the
resume a compact delta and preserve its durable handle.

Start a fresh clean replacement when independence is the point: a cold critic,
a second verification gate, or a downstream worker whose inputs changed enough
to invalidate its earlier view. Never resume a convenient old session for an
unrelated role merely because its handle exists.

If an upstream artifact changes after a downstream child read it, decide
whether the downstream work can be repaired by the same role or must be
restarted clean. Make that dependency decision explicit.

## Separate context from isolation and capability

Native children commonly share the parent's workspace even when their chat
context is clean. A no-edit sentence is useful doctrine but is not an enforced
filesystem boundary. A native child can also load the workspace's own
instruction files, such as `CLAUDE.md` and what it imports, before its first
step. When those would give away the answer a reader is meant to find, run that
reader as a separate process from a folder holding only its brief and inputs. For review-only work, combine the strongest controls the
host actually provides:

- a read-only capability or sandbox when available;
- an explicit no-edit/no-write child contract;
- a parent-owned `git status` or diff check before accepting the result.

For editful work, give each child a non-overlapping owner path or sequence
colliding work under one owner. Use a separate worktree only when isolation or
lifecycle truly requires it, and plan the merge rather than treating the
worktree as automatic integration.

Permissions, browser/device access, network access, and background lifetime are
separate choices. Do not use an external process merely to smuggle in a
capability the workflow has not authorized.

## Keep external topology parent-owned

The parent owns decomposition, the concurrency budget, and final integration of
the agents it launches. Parallelize work that is genuinely independent; do not
"maximize agents" as an end in itself. Account for available host slots, shared
files, external process cost, and the parent's ability to review every result.

A child may use native sub-agents only within the user's and parent's
authorized delegation scope and the active host's constraints. Available slots
alone do not authorize fanout; the parent accounts for shared build, device,
and process load before assigning concurrent work.

A child must not spawn external agents. A worker or reviewer started through
`$agent-delegate` — or through any other external process or session — may not
itself use `$agent-delegate`, launch another external Claude, Codex, Cursor
Agent, Grok, Kimi, or Antigravity (`agy`) session, or manually start a
coding-harness executable.
External topology stays parent-owned. Ordinary worker and critic prompts should
say both halves plainly. If peers need to communicate directly rather than
through the parent, choose a host-native team deliberately and name why that
topology helps.

## Reviews stop at the rounds asked for

A second opinion runs for the number of rounds the user named; with none named, one.
Its first pass finds what matters, each pass after that returns a smaller list, and
a strict reader always finds one more, so "review until it's ready" buys rounds and
never a verdict. In one audit a single plan took 179 reviews across 22 drafts, and
each review looked reasonable from inside its own round.

After the round, weigh what it found, fix what holds up, check your fixes yourself,
and call the work ready or not. A later review earns its place by itself: the work
changed in a way the first reader never saw, or the user asked. Where a real run can
settle the question, as a real purchase settles a payment path, run that before you
pay for another read of the code.

A review of a plan also asks whether each piece should exist and who asked for it,
because a reader handed a plan polishes the plan. A reviewer starts no reviewer,
native or external: the parent decides whether more review is worth it.

## Finish the owned processes

Retain the host, task/worktree, runtime stop handle, and process identity for
long-running work. Arm a bounded monitor at launch with a progress signal,
deadline, and stall action. Tool yield and worker completion do not prove that
their processes exited.

On success, failure, cancellation, timeout, or a changed approach, stop unwanted
task-owned workers, builds, servers, tunnels, watchers, and temporary devices
before retrying. Prefer the runtime's targeted stop; otherwise verify PID,
start time, and process-group/descendant ownership, request graceful shutdown,
then inspect and stop only confirmed survivors after a bounded grace period.
Check descendants and task ports on the actual host, including after SSH or
agent cancellation; never blanket-kill processes by name.

Before final handoff, the parent verifies this cleanup for every worker and
reports no unwanted owned jobs, or names each intentional remaining resource,
owner, stop handle, and end condition. Preserve shared services, BrowserOS neo,
other agents' devices, worktrees, durable evidence, and build caches. Inspect
survivors on resume after a crash; do not promise crash-proof cleanup.

## Require an integration-ready return

A useful child return tells the parent:

- whether the bounded task completed;
- what it learned or changed, with file and symbol anchors;
- which commands or checks ran and their results;
- unresolved findings, assumptions, blockers, or collision risks;
- the exact session/child handle and receipt path when continuation matters.

The parent verifies claims against current workspace truth, reconciles overlap,
decides what to accept, and owns the final user-facing answer. Claimed work
products are part of that truth: the parent loads the artifact itself and
verifies its substance — or assigns an inspector that returns extracted
evidence rather than a verdict — and adopts analytical conclusions only at
anchors it has verified. Child output is evidence, not automatic acceptance.

## Representative decisions

An independent Codex review normally uses a clean native child with explicit
no-edit guidance and a parent diff check. A Codex child that needs only the last
two chat decisions uses bounded native context. A requested `-p yolo` receipt
uses the external profile lane because that exact profile and artifact shape
are the point. A Claude cold review uses a clean named subagent; a Claude side
task that truly needs the whole conversation uses an explicit conversation
fork. A Claude implementer receiving accepted findings resumes its exact
subagent, while the next independent critic starts clean. A Claude parent
asking for a Codex opinion necessarily crosses providers and therefore uses an
external Codex session.

These examples illustrate the reasoning. They do not replace it.
