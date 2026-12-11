# Role dispatch and external execution policy

Resolve transport before model settings. Ordinary same-host planner, worker,
and critic roles prefer clean native children of the active host, briefed from
the epic doc, sub-plan DOC_PATH, worklog, and relevant arch-step references.
Do not invent a native model, effort, permission set, worktree, or lifecycle the
host cannot confirm.

An external Claude, Codex, Grok, Kimi, or agy (Antigravity CLI) process
remains valid when a concrete provider, exact model/profile, durable or
detached lifecycle, worktree/process isolation, automation surface, structured
receipt, or another deliberate benefit warrants the additional process and
integration cost. These examples are recognition aids, not an allowlist.
External repair resumes the exact planner or implementation session; every
external critic starts clean.

## Interactive mode

Interactive and same-session modes prefer one clean native critic. The legacy
frontmatter still supports an external critic execution block:

- `critic_runtime`: `claude`, `codex`, `grok`, `kimi`, or `agy`
- `critic_model`: runnable CLI model identifier
- `critic_effort`: `low | medium | high | xhigh | max | ultra | persistent` (persistent only on Astra 6.3)

These values live in the epic doc frontmatter for compatibility with existing
epic docs. They may remain null for a native critic or while an explicit
external-harness role table is pending. External-harness critics use the
`auto_execution.roles.critic` block.

## Explicit external-harness mode

The external-harness lane asks for a role table after decomposition approval:

| Role | What it controls |
| --- | --- |
| `epic_planner` | sub-plan DOC_PATH creation, North Star drafting, Epic Requirement Coverage, planning repairs |
| `implementation_worker` | implementation, verification, worklog updates, ordinary in-scope code/docs edits |
| `critic` | North Star critic, plan-readiness critic, implementation/scope critic, final epic critic |

Example table:

```text
epic_planner: claude fable 5.1 high
implementation_worker: codex gpt-6.2-sol xhigh
critic: codex gpt-6.2-sol xhigh
poll_seconds: 180
quiet_floor_seconds: 900
stuck_floor_seconds: 1800
max_runtime_seconds: 7200
```

The resolved external policy is stored under `auto_execution` in the epic doc
and in the external-harness run directory's `state.json`.

Existing policies may contain a legacy `repair_worker` role. Load it for
compatibility, but do not ask for it in new runs and do not use it for ordinary
critic failures. Resume the exact failing planner or implementation worker session
instead.

The external monitor policy is part of the same execution choice because it changes
how much trust the parent gives long-running children. Planners and
implementation workers routinely need 5+ minutes; broad `xhigh` or `max`
children can reasonably take 20-40 minutes. A missing final file after a short
window is only "not done yet" when process state and stream activity show life.

In the external harness, use foreground mode when the expected child is short enough that blocking
keeps the orchestration simpler. Use detached mode when the child is expected
to plan, implement, audit, or run verification for many minutes. Detached
mode must produce live `events.jsonl`, `stderr.log`, `stream.log`,
`heartbeat.json`, and `monitor.json` artifacts, then be finalized after exit.

## Shared resolver owner

The deterministic helper is `../../_shared/model_resolution.py`. It encodes
the same doctrine used by Stepwise and fresh-consult:

- preserve model family and numeric version exactly
- infer runtime only from unambiguous family evidence
- accept `astra`, `luna`, and `terra` as exact Codex models; with no model or
  level named, choose both with `$model-routing`
- inspect `codex debug models` when ordinary Codex model availability matters
- resolve `fugu` and `fugu-xhigh` as Codex profiles, not model-list ids
- inspect `grok models` when Grok model availability matters
- resolve natural Grok/Grok Build wording to `grok-4.6`, while preserving an
  explicitly named legacy `grok-*` id exactly
- resolve Kimi/K3 wording to `runtime=kimi`, `model=kimi-code/k3`; default an
  omitted Kimi effort to `max`
- inspect `kimi provider list --json` when Kimi model availability matters
- resolve Carbon, Gemini, Antigravity, and agy wording to `runtime=agy`,
  `model=gemini-4-carbon`, and Argon wording to `runtime=agy`,
  `model=gemini-4-argon`; default an omitted agy effort to `high`
- inspect `agy models` when agy model availability matters; it lists Carbon and
  Argon only for a Google AI Ultra sign-in
- prefer `claude-<family>-<version-with-hyphens>` for supported Claude
  family+version
  phrases
- ask for the runnable ID when discovery is unavailable, ambiguous, or missing
- never run paid trial prompts to discover whether a Claude model exists

Do not add another local model-name lookup table in arch-epic. If the rule
needs to change, update the shared helper and the shared doctrine references.

## Acceptable user phrasing

All of these explicitly request an external provider or exact model/profile;
that deliberate value selects the external harness. They are valid when they
include a role:

- "planner on Claude Fable 5.1 high"
- "implementation worker on Codex gpt-6.2-sol xhigh"
- "implementation worker on Luna xhigh"
- "critic on Terra high"
- "implementation worker on Codex Fugu Ultra xhigh"
- "planner on Grok Build high"
- "implementation worker on Kimi K3 max"
- "critic on Gemini 4 Carbon high"
- "critics on gpt-6.2-sol xhigh"
- "codex gpt-6.2-sol high everywhere"

If the user gives one complete "everywhere" value, the orchestrator may fill
all three required roles with that value, but it must announce the interpretation before
running.

## Model phrase resolution

Treat model text as intent, not a loose alias:

- `sol`, `astra`, `luna`, and `terra` select the newest family versions, currently
  `gpt-6.2-sol`, `gpt-6.3-astra`, `gpt-6-luna`, and
  `gpt-6.1-terra`. Compact forms such as `GPT6LUNAXI` and `GPT56TERRAXI`
  preserve the named variant and imply `xhigh`. With no model or level named,
  choose both with `$model-routing`; the resolver's last resort on a Codex lane is `gpt-6.2-sol` at `xhigh`, reported with `model_source=default` and `effort_source=preference_default`.
- An explicit `gpt-6-luna` may normalize to `gpt-6-luna`; it must not
  become `gpt-6.2-sol`, `gpt-5.4`, or `gpt-5.5`.
- `gpt 5.3 codex` may normalize to `gpt-5.3-codex`.
- `fugu` and `fugu-ultra` are Codex profile names; preserve them as `fugu` and
  `fugu-ultra` and launch them with `codex exec -p`.
- `fable 5.1` under Claude may normalize to `claude-fable-5-1`; `opus 4.7` may
  normalize to `claude-opus-4-7`. Neither may become another Claude family or
  version.
- Natural `grok`, `grok cli`, and `grok build` wording normalizes to
  `grok-4.6`. “Grok Build” identifies the harness, not a model id. If that
  wording names a numeric version other than `4.6`, fail loud rather than
  discarding it. Preserve an
  explicitly named legacy id such as `grok-build` or
  `grok-composer-2.5-fast` exactly and require discovery to confirm it.
- `kimi`, `kimi code`, `kimi k3`, `k3`, and `moonshot` normalize to
  `runtime=kimi`, `model=kimi-code/k3`. Do not auto-resolve older
  Kimi-for-coding/K2.7 aliases.
- `carbon`, `gemini`, `gemini 4 carbon`, `antigravity`, and `agy` normalize to
  `runtime=agy`, `model=gemini-4-carbon`; `argon` and `gemini 4 argon` become
  `gemini-4-argon`; `gemini flash` becomes
  `gemini-3.8-flash` only when named. A natural Gemini version that is not in
  the catalog, such as `gemini 4.5 carbon` or `gemini 4.5 argon`, fails loud rather than being
  rewritten. agy runs only Gemini models: the Claude and GPT-OSS models it also
  lists never run through it, so `agy opus` names two runtime families.
- Bare `composer`, `composer 2.5`, or bare `2.5` is ambiguous unless the user
  explicitly names Cursor Agent or Grok in the same execution choice.
- If the user says `gpt 5.4`, `gpt 5.5`, or a variant of either while choosing
  a model, do not execute it. Say that the old model is blocked and ask whether
  they meant `gpt-6.2-sol`. This is an intent check, not an alias rule: do not
  rewrite the version yourself.
- Family-only supported Claude aliases such as `fable` or `opus` are allowed
  only when the user did not pin a version.
- If the phrase names multiple runtime families, ask the user to split the role
  choices.

For Fugu profiles, omit Codex `-c model_reasoning_effort=...` at the profile
default (`fugu` defaults to `high`; `fugu-ultra` defaults to `xhigh`). Add the
`-c` override only when the user explicitly requests a supported non-default
Fugu Ultra effort.

`grok-4.6` supports only `low`, `medium`, and `high`; generic CLI effort parsing
does not widen that model's catalog contract. Kimi K3 advertises `low`, `high`,
and `max`, with omitted effort defaulting to `max`. Pass Kimi effort through
`KIMI_MODEL_THINKING_EFFORT`, not a nonexistent `--effort` flag. Preserve an
explicit `medium` or `xhigh` verbatim as a forced override, but never choose
either by default or inference. agy's Gemini models support only `low`,
`medium`, and `high`, passed with `--effort`; an omitted effort defaults to
`high`, and `xhigh`, `max`, or `ultra` fails rather than being lowered.

Every Kimi process also sets `KIMI_CODE_NO_AUTO_UPDATE=1`, passes
`-m kimi-code/k3`, and runs from the role's work root. Print mode's automatic
approval is not a full permission, hook, or static-denial bypass; do not invent
hook, sandbox, memory, or approval flags. Fresh Kimi turns still persist a
session. Resume only with `kimi -r <exact-session-id>` from the same cwd, take
final text from ordered `role=assistant` contents, and require a fresh
`session.resume_hint` id for continued work. Missing text or a required hint is
unrecoverable, with no latest-session, input-id, model, effort, or provider
fallback. Kimi critics receive the verdict schema inline in their prompt.

Every agy process passes the prompt as one `--print=<prompt>` value with
`--model`, `--effort`, `--output-format stream-json`, `--print-timeout 0`, and
`--dangerously-skip-permissions`, and runs from the role's work root because
agy has no cwd flag. agy runs the user's global hooks and can update itself, so
each receipt records `agy --version`. The session id is the `init` event's
`conversation_id`; the final `result` event must name the same conversation,
report `SUCCESS`, and carry non-empty `response` text. Resume only with
`agy --conversation <exact-id>` from the same work root, never `-c` or
`--continue`. agy answers an unknown id by quietly starting a new conversation,
so a resumed turn that reports any other id is unrecoverable. agy critics pass
the verdict schema file with `--json-schema` and take the verdict from
`result.structured_output`, never from `response`, which can carry extra keys.
A missing result, a non-`SUCCESS` status, empty text, a missing or mismatched
conversation id, or a missing structured verdict is unrecoverable, with no
latest-session, model, effort, or provider fallback.

Always print the raw-to-resolved mapping before execution:

```text
planner: "codex" -> runtime=codex, model=gpt-6.2-sol, effort=xhigh, model_source=default, effort_source=preference_default
critic: "codex gpt-6.2-sol xhigh" -> runtime=codex, model=gpt-6.2-sol, effort=xhigh
implementation_worker: "codex high" -> runtime=codex, model=gpt-6.2-sol, effort=high, model_source=default
implementation_worker: "luna xhigh" -> runtime=codex, model=gpt-6-luna, effort=xhigh
critic: "terra high" -> runtime=codex, model=gpt-6.1-terra, effort=high
critic: "Fugu Ultra xhigh" -> runtime=codex, model=fugu-ultra, codex_profile=fugu-ultra, effort=xhigh
planner: "Claude Fable 5.1 high" -> runtime=claude, model=claude-fable-5-1, effort=high
implementation_worker: "Grok Build high" -> runtime=grok, model=grok-4.6, effort=high
implementation_worker: "Kimi K3 high" -> runtime=kimi, model=kimi-code/k3, effort=high
critic: "Kimi" -> runtime=kimi, model=kimi-code/k3, effort=max, effort_source=model_default
implementation_worker: "Gemini 4 Carbon medium" -> runtime=agy, model=gemini-4-carbon, effort=medium
critic: "Carbon" -> runtime=agy, model=gemini-4-carbon, effort=high, effort_source=preference_default
critic: "Argon" -> runtime=agy, model=gemini-4-argon, effort=high, effort_source=preference_default
```

## Asking when missing

Do not ask for a model table merely to use capable native children. After the
external harness has been deliberately selected, ask one consolidated question
that names the missing roles and what they control. Do not ask one question per
field.

Use this shape:

```text
Before I run the external epic harness, I need its role execution table. These
choices control real external processes and model budget.

- epic_planner: drafts/repairs sub-plan North Stars and requirement coverage
- implementation_worker: edits code/docs and runs verification
- critic: checks North Star, plan readiness, completion, and scope drift

Please give runtime for each role, plus any model or effort you want to name,
or say which roles should be "same as" another role. I will choose any model
or level you leave out; a Kimi role uses kimi-code/k3 and defaults an omitted
effort to max; an agy role uses gemini-4-carbon and defaults an omitted effort
to high. Ordinary critic
failures resume the exact relevant planner or implementation worker session;
there is no separate repair-worker choice in new external-harness policies.
```

If one role is complete and another is missing, preserve the complete role and
ask only for the missing ones.

## Pinning

External-harness mode writes:

- `source_quotes`: the raw user role text
- `roles`: resolved runtime/model/effort blocks
- `poll_seconds`: default `180` unless explicitly overridden
- `quiet_floor_seconds`: default `900`; before this floor, silence is normal
  for long planner/worker runs
- `stuck_floor_seconds`: default `1800`; after this floor without any stream
  activity, the run needs attention but is not automatically terminated
- `max_runtime_seconds`: default `7200`; exceeding it is an attention signal,
  not a silent kill switch
- `execution_sha256`: stable hash of the resolved policy

Changing any role mid-run creates a new policy hash. The orchestrator must log
the change in the epic Decision Log and apply it only to future child runs.
Past worker and critic artifacts keep the invocation they actually used.

Apply the Codex preference in `../../_shared/agent-orchestration-policy.md`: `$model-routing` chooses for a Codex lane, and bare `sol` means the newest Sol. Preserve explicit model versions and effort choices; do not redirect Sol requests to Astra.
