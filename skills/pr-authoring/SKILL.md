---
name: pr-authoring
description: "Write and publish high-quality GitHub pull requests from real repo changes. Use when the user asks to create, open, author, update, or publish a PR, or to turn the current branch/diff into a GitHub PR body/title. This owns PR authoring plus GitHub publication; it is not for code review, release notes, changelogs, or merely printing a suggested PR description."
metadata:
  short-description: "Write and publish GitHub pull requests"
---

# PR Authoring

Use this skill when the user wants a GitHub pull request written and published, not merely drafted.

This is a prompt-only skill. Do not add scripts, controller state, or test harnesses to execute it. Use the host runtime's available GitHub-capable tool or connector to publish the PR.

## When to use

- The user asks to write, create, open, update, or publish a PR.
- The user wants the current branch, diff, commit range, or completed change turned into a polished GitHub pull request.
- The user wants a PR title/body that explains why the change exists, how it works, what changed, risk, rollback, and verification.
- The user explicitly cares that the PR be published to GitHub, not handed back as text.

## When not to use

- The user wants a findings-first code review before merge. Use the host
  agent's normal review response.
- The user wants release notes, a changelog, commit messages, or a design doc rather than a GitHub PR.
- The repo has no GitHub remote, no publishable branch, no meaningful change set, and no user-supplied PR target. Stop and state the blocker.
- Publishing is impossible because the runtime lacks GitHub access or authentication. Stop and state the blocker instead of printing a pretend PR.

## Non-negotiables

- Publishing is part of the deliverable. Create or update the GitHub PR before returning whenever the required GitHub access exists.
- Work from repo truth: local instructions, branch state, diff, commits, existing PR state, existing repo PR template, and user-provided intent.
- Use `references/pr-body-scaffold.md` as the quality scaffold, not as a paste-all template.
- Choose the relevant narrative lane for the actual change: bug fix, feature, ops/infra, refactor, performance, or a focused mix.
- Delete every placeholder and omit irrelevant sections. Never include template notes, old heading instructions, or empty checklist items.
- Explain why the change exists and how it works. The code already shows what changed; the PR should make review faster and safer.
- Do not invent verification, rollout, rollback, blast radius, metrics, or architecture facts. If evidence is missing, say what is known and what was not verified.
  Check the substance of evidence before repeating its claim. A reviewer uses
  a screenshot to judge what a user will experience, so inspect the image and
  the capture's relationship to the real build, state and device. A working
  URL, a decodable PNG or a passing test says nothing about that relationship.
  A widget-test image with broken font glyphs cannot demonstrate the finished
  screen; a polished admin preview can hide the customer's surrounding flow;
  a desktop capture can miss the mobile layout the change affects. Seeded
  account facts can make a real app state reachable, but explain the seed and
  preserve the app's rendering and context. The reviewer may never have seen
  the original screen. A clean after image can still make a restored layout
  look like a redesign when the original is absent. When the evidence claims
  a visible difference, show matching before and after states and explain
  the difference beside them. Preserve shared context so a different account,
  viewport or capture setup does not masquerade as a product change. Ask:
  can this reader see what changed, and what can these artifacts substantiate?
  Copy works the same way: just as screenshots show the screen before and
  after, a particularly copy-heavy change shows the copy before and after,
  side by side, so the reviewer reads what changed instead of a summary of
  it. That includes rewritten lesson lines, glossary cards, notifications
  and store text, and a skill or prompt change whose output is copy: show
  what it wrote before and after on the same input.
- For plan-backed work, include a compact scope receipt: canonical plan path,
  one-line human-authorized outcome, approved initial convergence closure or
  `none`, explicit human-approved expansions or `none`, and material
  out-of-scope findings intentionally not built. Point to plan anchors; do not
  copy the contract or create a second plan.
- **Record linkage:** Give the record the PR belongs to a line of its own in
  the body, `Part of: <record id or link>`, unless the repository names another
  form. Trackers place a PR by that line, by the one issue it closes or by a
  record id in brackets that ends its title, and they skip the prose. A PR that
  only mentions its record in a sentence belongs to nobody, so once the session
  that wrote it ends, nobody who knows the work is shown it and a finished
  change can sit unmerged for days. Name the record the work was asked on: the
  task, the issue it fixes or the plan it builds. Pure maintenance, ops, CI or
  release chores that have no tracked work item take the repository's
  maintenance exemption. Never make up a record to fill the line.
- Every PR body includes a brief plain-text `## User-Facing Changes` summary
  (what a player or user sees, reads, hears, or does differently, or `None.`
  when nothing user-visible changes) plus `Fixes a break:` / `Closes #N` when
  applicable (`pr-metadata`). Real visual QA proof lives on the pod dashboard
  record or approval card (`C-138`) rather than mandatory embedded PR-body
  screenshots. Include screenshots in the PR body only when they
  genuinely help the reviewer see the change. Check the target repository's
  `AGENTS.md` and merge contract for merge authority and founder holds
  (`manual-review-and-release`).
- Verify every embedded image URL before publishing: it must be HTTPS and
  return HTTP 200 with an image or video content type. `file://`, localhost,
  and local filesystem paths are forbidden. A dead image is a publication
  blocker, not a caveat.
- Say how you tested it: who you tested as (a new player, one with months of
  history, a member), what you did and what you saw. For most changes that is
  all a reviewer needs. When the change needs a second person to test it
  (`$how-much-to-test` says which do, where the workspace has it), include a QA
  Test Plan as well: what someone else still has to check, and what can show it. Whoever reads it books people and devices from your
  words, and the change waits for them, so start from what you have already
  shown. A check that runs the real screen or the real server, fails on the old
  code and passes on yours has settled its question, and a tester repeating it
  on a phone learns nothing new. Say what you ran and what it showed. It counts
  the same when you've since deleted it. The plan is the rest:
  whatever a person will see that no such check covers, and whatever the checks
  had to pretend, such as how the app starts, a slow or lost connection, a
  purchase sheet, a push, the keyboard, an animation, or a flow of new screens
  nobody has walked together. Write that as numbered steps on a real build
  with the expected result per step, runnable by a non-engineer, on the fewest
  devices that can show it; the setup lane that gets a tester into the right
  state (account type, seeded data, dev-menu toggle, internal build), or
  exactly what an engineer must hand the tester; and a link to a visual guide
  when the path is more than a couple of steps. When nothing is left, say so
  and ask for no device: a number that was computed wrongly, and is drawn by
  the real screen in a test that failed before the fix, is one of those. A
  walk the repository or its shipping procedure always asks for, such as a real
  purchase, still stands.
  "Verified locally" is never the plan, because it doesn't say what was
  checked or what could still be wrong.
- Every bug-fix PR includes a `Reproduction: Before And After` section: the
  exact steps that made the bug happen without the fix with the observed
  failure, then the same steps with the fix and the observed correct
  behavior, naming the commit or build on both sides. The pair is the proof
  that the fix fixes the bug rather than a theory about it. Reproduce it where
  the fault lives. A check that fails on the old commit and passes on yours is
  the whole pair when it runs the code at fault for real. Writing it down here
  is the proof, so the check itself can go. Whether it stays as an automated
  test is a separate question, which `$how-much-to-test` answers where the
  workspace has it. A fault that only a device, its operating system or a store
  can show needs a build on a device.
  Compressed triggers, seeded state, and direct entry at the failing step are
  encouraged over soaks and full-journey replays; name the compression so the
  reader knows why it is equally valid. If you couldn't make the bug happen,
  say why, and what you're going on instead.
- Do not turn the final answer into "here is the PR text." The final answer is a publication receipt plus any real caveats.

## First move

1. Identify the PR target: current branch by default, or the user-specified branch, diff, commit range, or existing PR.
2. Read the governing repo instructions and any repo-local PR template.
3. Inspect the branch relationship, changed files, diff, and recent commits enough to explain intent, implementation, risk, and verification accurately.
4. Check whether a PR already exists for the branch so the work updates the right GitHub object instead of creating a duplicate.
5. Read `references/pr-body-scaffold.md` and select only the useful structure for this change.

## Workflow

1. **Map the change.** Summarize the user-facing purpose, changed subsystems, important design decisions, compatibility impact, and likely reviewer concerns from repo evidence. Summarize any user-facing changes plainly in `## User-Facing Changes` (visual QA proof against approved mocks lives on the record or approval card under `C-138`).
   For plan-backed work, recover the human scope and approval anchors before
   treating the latest plan text as authority.
2. **Choose the PR shape.** Use the vendored scaffold to pick the minimum set of sections that fit the change. Prefer a shorter precise PR over a comprehensive but noisy one: lead with **What** changed before **Why**, and use tight bold-lead bullets or compact tables per section rather than prose walls.
3. **Write the title.** Make it specific and reviewable. Avoid template headings, vague verbs, and implementation-only titles when the user impact is clearer.
4. **Write the body.** Include the real problem or motivation, approach, notable implementation details, blast radius, verification, and follow-up boundaries that matter for this PR.
5. **Validate the body.** Remove placeholders, unsupported claims, irrelevant template sections, stale file names, and any text that could have been written without reading the diff. Confirm `## User-Facing Changes` (and `Fixes a break:` / `Closes #N` when applicable) is present and truthful; if any image is embedded, open it to judge what it shows before verifying its published URL.
   Confirm the diff does not exceed the scope receipt. If it does, stop for
   subtraction or a human approval/re-approval instead of publishing a laundered
   scope story.
6. **Publish to GitHub.** Use the available GitHub-capable path in the current runtime to create or update the PR with the final title/body.
7. **Return the receipt.** Give the PR URL, title, whether it was created or updated, and any concise caveats such as missing verification or blocked publication.

## Quality bar

- Great PRs make the reviewer's first pass obvious: why this exists, what changed, what could break, how it was verified, and what is intentionally out of scope.
- The body should sound like an engineer who owns the change, not a formatter replaying filenames.
- The scaffold should improve judgment and completeness without bloating the PR.
- Weak PRs are generic, placeholder-heavy, unsupported by the diff, or complete-looking but unpublished.

## Output expectations

- On success: return the GitHub PR URL, title, created/updated status, and a compact verification/caveat note.
- On blocked publication: return the exact blocker and the next concrete action needed to publish. Do not include a full standalone PR draft unless the user explicitly asks for it after the blocker.
- Do not run unrelated tests or reviews just to fill the PR body. Report only verification that actually happened or was already evidenced by the repo.

## Reference map

- `references/pr-body-scaffold.md` - vendored PR body scaffold with narrative lanes and quality examples for bug fixes, features, ops/infra, refactors, performance work, and elite PR traits.
