---
name: prompt-authoring
description: "Write, edit, refactor, or audit prompts and reusable prompt contracts, including Markdown-backed Codex goal prompt files and paste-sized /goal prompts, so they match the user's intent, evidence needs, constraints, completion rules, and output expectations without becoming brittle or overbuilt. Use for casual prompt-writing asks, system/agent/reviewer prompts, prompt repair, anti-heuristic refactors, and findings-first prompt audits; build any judgment the prompt must carry with $intuition-building, and use $skill-authoring for skill packages."
---

# Prompt Authoring

Use this skill when the work is prompt authoring or prompt repair, not generic writing.

The user does not need to name a mode, prompt type, or formal input shape.
Treat casual requests like "write me a prompt that does this" as first-class
prompt-authoring work: infer the prompt shape, make reasonable assumptions,
write or repair the prompt, and only ask when missing information would
materially change the result or create real risk.

Match the recipient's freedom and response depth to the judgment the user
needs. In an expert consultation, preserve its ability to reinterpret evidence
and change the approach. Keep the parent's final presentation requirements
separate: a concise summary for the user does not require a capped assessment
from the expert. A focused verification task may legitimately need a narrower
answer. Apply this distinction to the actual prompt and its supporting inputs.

## Install

```bash
git clone git@github.com:aelaguiz/arch_skill.git
cd arch_skill
make install
```

## When to use

- The user wants a new prompt, system prompt, skill prompt, agent prompt, reviewer prompt, or reusable prompt contract.
- The user wants an agent prompt to create, resume, replace, or coordinate other model agents without leaving the dispatch semantics implicit.
- The user wants a Codex goal prompt or goal prompt file written or rewritten so an agent can pursue an outcome without guessing done-ness.
- The user describes a job in plain language and wants a prompt that will make a model do it well.
- The user wants `SKILL.md`, skill references, or bundled agent prompts written with prompt-quality discipline.
- The user wants to strengthen an existing prompt without rewriting its entire personality.
- The user wants a prompt refactored so brittle heuristics become examples, rationale, or litmus tests.
- The user wants a findings-first audit of a prompt for myopia, wrong-layer content, weak commander’s intent, or hidden heuristics.

## When not to use

- The task is ordinary copy editing, summarization, or product-spec writing rather than prompt design.
- The user only needs a sentence polished, not a prompt contract repaired.
- The task is skill packaging, runtime metadata, trigger boundaries, install behavior, or validation of a skill package; use `$skill-authoring` instead.
- An existing prompt must be edited or audited, but the prompt text is unavailable.

## Non-negotiables

- **Infer the job and match structure to stakes.** Do not make the user classify a prompt or wait on optional details: infer the job from normal language, blend prompt-type lenses when several apply, choose the lightest shape that can work, and name only material assumptions. Keep simple relays and same-role revisions to short deltas; use a fuller contract only when durability, reuse, tools, validation, or risk justifies it. Sequencing an approved architecture preserves its final destination rather than authorizing redesign.
- **Teach destination, stakes, and judgment over mechanical rules.** Keep commander's intent at the mission level, build any judgment the prompt must carry with `$intuition-building` (stakes, why, turning edges, examples and counterexamples), and push back hard against keyword lists, lookup tables, canned action menus, and myopic heuristics. When refactoring, preserve useful prompt magic by lifting the durable principle upward and demoting heuristics into illustrative examples or recognition tests. Treat skill prose as prompt prose (leaving packaging, trigger metadata, and runtime boundaries to `$skill-authoring`).
- **Keep recipient judgment independent and open when judgment is the point.** Whenever a prompt creates, resumes, replaces, or coordinates another model agent, apply `../_shared/agent-orchestration-policy.md` to the actual populated brief (not only the skeleton): make its seven dispatch dimensions coherent, give bare `fresh`, `fork`, `resume`, or `parallel` terms an operational meaning (or delegate to the shared policy), separate authoritative facts and decisions from caller conjecture so the recipient can overturn caller framing, and let the shared policy own cross-skill semantics. For any open expert consultation (any model), hand over canonical sources whole rather than summarizing them, state your current status as a challengeable belief, ask about real intent and risks (see `references/examples-and-anti-examples.md` Cases 16–17 and the [consultation templates](https://github.com/aelaguiz/arch_skill/blob/main/skills/chatgpt-web/references/consultation-templates.md)), and avoid verdict tokens, answer caps, scope fences, or commit SHA pins whenever they would trade genuine judgment for an easy summary; keep strict footers, caps, or revision pins only when the lane or question genuinely depends on them (such as `$fresh-consult` or a regression tied to a specific commit).
- **Point to source truth instead of duplicating it, and keep goals real.** Work only from accessible prompt text and sources (ask when prompt text to edit or audit is missing; proceed from a useful brief when creating). For Codex goal prompts (`references/codex-goal-prompts.md`), prefer a Markdown file for rich or long-running goals and paste-sized `/goal` text only when needed (leaving headroom under Codex's 4,000-character `/goal` limit), reference authoritative docs instead of copying them, preserve the user's real desired world state rather than softening execution into diagnosis, and teach forward motion through deeper reads, disproof tests, and required review.
- **Fix the highest layer that owns the misunderstanding.** Do not smear patches across a prompt or bolt local rules onto lower sections when the mission, stakes, or ground truth at the top is what broke; repair the owning layer and remove lower rules made redundant.

## First move

1. Infer the job from the user's natural language: create, patch, restructure, or audit. Do not ask the user to choose a lane.
2. Read `references/prompt-pattern-contract.md` when authoring or auditing a durable multi-section prompt, or pick the lightest shape that fits the ask.
3. Silently identify the prompt shape or blended shapes: reusable contract, personality/collaboration, outcome-first task, evidence/retrieval, creative drafting, formatting/audience, tool-use/workflow, validation, runtime communication, or implementation planning.
4. If the target prompt dispatches model agents, read `../_shared/agent-orchestration-policy.md` before drafting or auditing it.
5. Read the smallest additional reference that matches the job:
   - `references/codex-goal-prompts.md` when the target artifact is a Codex goal prompt, goal prompt file, paste-sized `/goal` prompt, or persistent goal objective
   - `references/workflow-and-modes.md` for internal work-lane routing and output expectations
   - `references/prompt-types-and-selection.md` when the prompt is not just a reusable agent, skill, reviewer, or workflow contract
   - `references/high-leverage-sections.md` for system context, quality bar, output contracts, and rationale patterns
   - `references/edit-refactor-audit.md` for repair loops, litmus tests, and section-targeting
   - `references/examples-and-anti-examples.md` when you need grounded examples or want to sanity-check framing
   - `$intuition-building` when the prompt must carry judgment the agent will apply to cases nobody can list in advance

## Workflow

1. Lock the user's real job and desired outcome before touching wording.
2. Choose the lightest prompt shape that can work. Use a full sectioned contract only when durability, reuse, tools, validation, or risk justifies it.
3. Blend prompt-type guidance when the job needs it, such as personality plus evidence rules plus completion conditions.
4. For an agent-dispatch prompt, make the seven dispatch choices coherent at
   the point where work is launched and audit the populated brief for hidden
   caller framing. State the choices in the smallest useful place rather than
   turning them into a serialized form or routing table. A fixed template does
   not excuse parent-filled goals, success criteria, reading lists, or
   checklists that silently promote conjecture into authority.
5. Keep commander’s intent and success/failure higher than process mechanics.
6. Make the rich sections carry real weight: system context, quality bar, output contract, evidence policy, completion rules, and error handling should teach stakes and judgment, not just fill space.
7. For goal prompts, put the desired world state first, then only add context, workflow rules, signoff, and evidence requirements that change behavior. Reference authoritative docs by path instead of restating them.
8. Repair the highest layer that owns the misunderstanding (mission, stakes, or ground truth before local steps) and remove lower rules made redundant.
9. Use examples and rationale to illustrate the principle, never to replace the principle.
10. Run the anti-heuristic, overbuild, and hidden-context checks before returning.

## Output expectations

- `author` / create: return the finished prompt, plus only the shortest note needed to explain any important assumption.
- `edit` / patch: return the patched prompt and a short explanation of which section changed and why.
- `refactor` / restructure: return the rewritten prompt and a short note on what useful behavior was preserved versus relocated.
- `audit` / review: return findings first. Name the issue, why it is risky, and exactly which section should change. For an agent-dispatch prompt, identify any missing, conflated, or contradictory dispatch decisions and any caller conjecture laundered into the goal, success bar, evidence boundary, or checklist rather than merely counting vocabulary.

## Reference map

- `references/workflow-and-modes.md` — choose the internal work lane and keep the output shape honest without making users name modes.
- `references/codex-goal-prompts.md` — write Codex goal prompt files and paste-sized `/goal` prompts as outcome-driven mission briefs with source truth pointers, quality bars, evidence, persistence rules, first-class signoff, and no competing source-of-truth duplication.
- `references/prompt-types-and-selection.md` — use prompt types as internal lenses for general-purpose asks, blended prompt shapes, evidence rules, drafting guardrails, runtime communication, validation, and completion behavior.
- `references/prompt-pattern-contract.md` — a menu of concerns durable prompts may need, layer ownership, and common anti-patterns.
- `references/high-leverage-sections.md` — how to make system context, quality bar, schema, and rationale sections actually teach.
- `references/edit-refactor-audit.md` — how to repair prompts without flattening them.
- `references/examples-and-anti-examples.md` — real repo-derived examples and anti-examples; use them to teach, not to cargo-cult.
- `../_shared/agent-orchestration-policy.md` — shared transport, context, continuation, isolation, topology, and return semantics for prompts that dispatch model agents.
