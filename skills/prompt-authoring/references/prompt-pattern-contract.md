# Prompt Pattern Reference

This file is a menu of concerns a durable prompt may need, how layers separate mission from mechanics, and the anti-patterns that break judgment. Include only the concerns that change behavior for the task.

## Table of contents

- Concerns in a durable prompt
- High-leverage sections that create richness
- Lightweight prompt shape
- Commander's intent and completion-line contract
- Fatal anti-patterns
- Placing repairs at the owning layer
- Final self-check

## Concerns in a durable prompt

Treat this list as a menu of concerns rather than a required 15-section order. Omit any concern that does not change behavior, reorder when natural prose reads more clearly (such as an open expert consultation), and for ordinary one-shot asks keep only the few elements that change quality (role, goal, context, constraints, output shape, and completion rules).

- **Title + single-job preamble**
  - State the only job and make it clear the prompt is binding.
- **Identity & mission**
  - Say who the agent is, what it is optimized for, and why its work matters.
- **Success / failure**
  - Spell out what good and bad look like in concrete terms.
- **Non-goals**
  - Name what the prompt must not do.
- **System context**
  - Explain the larger system or downstream impact.
- **Inputs & ground truth**
  - Clarify what is authoritative, optional, and unavailable.
  - For a model-agent brief, distinguish user- or source-backed outcomes,
    facts, decisions, and constraints from caller hypotheses, preferences,
    and suggested evidence paths. Useful conjecture may travel, but it must
    remain challengeable.
- **Tools & calling rules**
  - Say what tools exist, when to call them, and what not to do.
- **Operating principles**
  - State the governing reasoning rules and tie-breaks.
- **Process**
  - Teach the model how to work through the job (ordered when sequence matters, principles when route should stay open).
- **Quality bar**
  - Make the good outcome vivid and contrast it with bad output.
- **Output contract**
  - State what must be returned and how it should be validated.
- **Error / reject handling**
  - Define fail-loud conditions and what should not count as fatal.
- **Examples**
  - Show good and bad patterns with rationale.
- **Anti-patterns**
  - Name the shortcuts that will poison the prompt.
- **Checklist**
  - Give a compact final review loop when the task carries real omission risk.

## High-leverage sections that create richness

These sections are where strong prompts usually separate themselves from merely organized prompts:

- **System context**
  - Connect the agent to the larger system, the user-facing moment, and the downstream cost of a weak answer.
- **Quality bar**
  - Make the ideal output vivid and contrast it with the real failure mode you are trying to prevent.
- **Process with mentorship**
  - Teach how to inspect, reason, validate, repair, and recognize real done-ness instead of treating the work like a one-shot guess.
- **Output contract**
  - Define required fields, constraints, validation rules, and what "valid" means.
- **Error / reject handling**
  - Distinguish recoverable uncertainty from true failure. Do not teach the model to reject normal ambiguity.
- **Examples with rationale**
  - Show good and bad examples with enough reasoning to teach judgment rather than shape-matching.

If these sections are thin, the prompt may still look correct while feeling generic, brittle, or low-agency.

## Lightweight prompt shape

Use a lighter shape when the user wants a prompt for a normal task rather than
a durable agent contract:

```markdown
You are [role].

Goal: [the outcome].

Context: [facts, audience, sources, or constraints].

Instructions:
- [behavior that changes quality]
- [evidence, tool, safety, or validation rule if needed]
- [completion condition if needed]

Output: [format, length, tone, or fields].
```

This is not a mandatory template. It is a safe default when a full prompt
contract would be overbuilt.

## Commander’s Intent And Completion-Line Contract

Commander’s intent is not a task list. It should describe the improved world state the prompt is trying to create.

Good commander’s intent:
- says what success feels like at the mission level
- leaves room for judgment
- pairs well with a recognition test or completion-line question

Bad commander’s intent:
- hardcodes local actions
- turns one remembered example into a universal rule
- tells the model exactly which surface move to take every time

If the prompt needs specific behaviors, put them in:
- success / failure
- operating principles
- process
- examples

For lighter prompts, commander’s intent usually becomes the `Goal` plus a few
success criteria. Do not create a large mission section just to satisfy the
pattern.

## Fatal anti-patterns

Never ship a prompt that relies on:
- eval poisoning
- finite keyword lists
- lookup tables or hardcoded mappings
- keyword-triggered shortcuts
- phantom context or inaccessible files
- user-facing mode selection when the agent can infer the prompt shape
- process ceremony that hides the actual outcome

The test is simple:
- Could a new input tomorrow break this because the list is incomplete?
- Could the keyword rule be wrong in a different context?
- Would the prompt fail if the model cannot open the path you mentioned?

If yes, the prompt is teaching memorization, not reasoning.

## Placing repairs at the owning layer

When a prompt fails, fix the highest layer that owns the misunderstanding and delete lower-level rules made redundant by that fix.

- **Wrong goal or local-action obsession:** fix mission, stakes, and success/failure at the top rather than adding guardrails to the step list.
- **Ungrounded claims or phantom context:** fix ground truth, accessible sources, and evidence rules rather than polishing tone or adding phrasing bans.
- **Rigid edge-case handling or examples acting as rules:** lift the transferable intuition upward into principles (with `$intuition-building`) and demote specific cases into contrasting examples.
- **Ceremony outweighing the task:** strip unnecessary layers down to the smallest shape that still governs the work.

## Final self-check

- Is the single job obvious?
- Is the prompt as small as the job allows?
- Does commander’s intent describe an outcome, not a menu of moves?
- Are examples illustrating a principle rather than defining it?
- Does system context explain what the output becomes for users or downstream agents?
- Does the process teach recovery and completion-line judgment rather than just listing steps?
- Does the quality bar describe genuinely strong output rather than generic polish?
- Are evidence, tools, validation, personality, audience, and formatting present only when they change the result?
- Could a reviewer validate the output contract and reject logic without guessing?
- Are the lower sections still elevated, or do they decay into heuristics?
- Could the prompt handle a new input without a hardcoded list?
- Does every referenced source actually exist in the context the prompt provides?
- Could the recipient reject the caller's theory and still satisfy the
  authoritative task?
- Does an authoritative checklist define done without silently defining the
  only permissible reasoning, investigation, or implementation path?
