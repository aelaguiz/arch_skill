---
name: readable-reports
description: "Write or rewrite reports, status updates, morning and weekly reports, audit summaries, delivery reports, decks, sheet notes, and status answers so a smart, busy expert reader can parse them in one pass: every sentence has a subject and a verb, every thing is named in plain words with its code or number after it, every PR, issue, document, or message is a labeled link, every status carries its cause and next step, numbers arrive with their comparison, the answer comes first, and the report never talks about itself. Use when a reader says an artifact is confusing, hard to parse, too dense, jargon-heavy, or a wall of text, when an artifact must be rewritten so it can be read at a glance without being dumbed down, or as the final writing pass of any skill that publishes a report. Not for public-facing voice or AI-tell gating of marketing prose, HTML report styling, spreadsheet layout, prompt or skill authoring, or deciding what the report should conclude."
metadata:
  short-description: "Make reports readable in one pass by a smart, busy expert"
---

# Readable Reports

Use this skill when the work is the words of an artifact a busy expert will
read: a report, a status table, a morning or weekly update, an audit summary,
a delivery report, a deck, a sheet's notes column, or a chat answer that
reports state. The facts stay exactly as rich as they were. What changes is
how much the reader has to reconstruct to understand them.

Two failure modes this skill exists to end: dense, coded prose that forces an
expert to stop everything and decode every sentence, and over-simplified prose
that talks down to them by renaming real components or explaining basics they
already know.

The bar: a smart, engineering-minded executive can read it at a glance and
understand it without dropping everything to focus on every word.

This is a prompt-only skill. It ships doctrine and worked repairs; no scripts.

## When to use

- The user says a report, update, deck, or answer is confusing, dense,
  jargon-heavy, hard to parse, or a wall of text, and wants it readable
  without losing precision.
- A skill that produces a report (morning priorities, weekly ops, audits,
  replay reviews, delivery reports) is about to publish; run this as the
  writing pass on the body before rendering or sharing.
- The user asks for a status, summary, or explanation "in plain English" and
  is an expert who will reject being talked down to.
- A table, status row, or alert reads like the tool that produced it
  (merge states, flag names, job statuses, internal ids) instead of English.

## When not to use

- Public or community copy that needs the house voice and the AI-tell gate:
  use the surface's voice skill and `fc-authored-copy`. This skill may still
  run first for parse cost; the gate owns publication.
- The HTML theme, CSS, or page chrome of a report: the report theme skill.
- Spreadsheet layout, freeze panes, cell formats: `$spreadsheet-formatting`.
  This skill owns the words in a notes cell, not the grid.
- Building or restructuring a slide deck: `$deck-authoring`. It owns the
  deck's flow, slides, and visuals and calls this skill for the words.
- Writing a prompt or a skill: `$prompt-authoring`, `$skill-authoring`.
- Deciding what the report should find or recommend. Resolve the substance
  first; bring the result here.

## The reader

A senior engineer who owns or built the system and has not been inside this
work today. He does not hold yesterday's plan, the agent's session, or the
tool's vocabulary in working memory. He wants the plain sentence about what
happened first and the exact technical term second — once he sees the change
in plain English, he maps it straight onto the engineering reality (for
instance, recognizing a reverse-incompatible build without needing the concept
explained). He will not be told what any engineer knows, and he will not be
made to look up what only the writer knows. He reads to decide. When the
reader is Amir, "Writing to Amir" in your global instructions is how he reads;
this skill is the craft of meeting it in a report's words.

Two failures, one cause: the writer chunked the work into private labels
(the stacked PR chain becomes "root" and "children"; GitHub's merge state
becomes "clean") and forgot the reader has not. Over-correcting produces the
other failure: explaining what a pull request is. Never explain the field.
Always name the thing.

## How readable prose works

Treat these as ways of seeing what raises or lowers parse cost for an expert
reader, rather than a mechanical style checklist. Every principle has a
turning edge where applying it blindly makes the page worse.

### 1. Lead with the answer and write complete sentences

Open the report with one unhedged sentence that carries the takeaway, and let
each body section open with its point; a body heading states something the
reader can act on without reading underneath ("Lifecycle is stuck on two
unshipped PRs"), not a vague topic label or noun stack. If a single caveat
changes the decision, the caveat *is* the answer.

Lead every report, section, and record with **WHAT** (what changed, what we are doing, or the verdict) before **WHY** — never bury the concrete action under a background preamble.

Write narrative prose as real sentences with a named actor and a verb
("the player tapped one of the two buttons and the screen recovered", not
passive abstractions or arrows, slashes, and `=` signs standing in for verbs).
An imperative is a complete sentence ("Ship the purchase repairs."). **In comparison tables, status cells, and scannable cards, prefer crisp labeled values and 1-line phrases over 3-sentence prose cells** — a 55-word paragraph inside a table cell defeats the table; put the short state/number/owner in the cell and any longer explanation in a short note underneath. When a
sentence runs long, cut a secondary fact rather than stripping the grammar.

*Where it turns:* column headers, row labels, appendix headings, and source
tails stay crisp labels (`| Person | Where it stands | Next |`, never a
sentence in a header). A grid of numbers stays a grid with units in the header
and one summary sentence above it — never rewrite numeric cells into prose.
Likewise, clarity does not mean padding: a rewrite that comes out longer than
the original usually added narrated sources, repeated shapes, hedges, or notes
about unchecked trivia; only expanding cryptic fragments into complete
sentences earns extra words.

### 2. Name things in the reader's world and link every object

Replace the writer's private labels — minted codes (`W3`, `MW-064`), raw tool
states (`CLEAN`, `BLOCKED`), session-local nouns (`root`, `children`, `the
reset`, `the stack`), coined metaphors (`three links`), and internal query or
JSON field names (`store grants`, `canonical terminal`) — with what a person
did or saw ("29 people bought through the store and got Plus; the app recorded
none of them as a finished purchase"). Put the exact code, number, or token in
parentheses after the plain name when someone may search for it. Keep one
plain name per thing across the page and across editions, one clock (the
reader's, stated once), and newest items first in vertical lists.

Make every PR, issue, commit, document, dashboard, message, or file a
clickable link labeled with what it is and its number or title (linking the
GitHub, Slack, or Google URL the reader can open, falling back to a local path
only when no URL exists). Attach a specific source (such as a message, PR, or
a Poker Skill record number ID like `N-…`) directly to the fact it supports or
in a short tail after the cell — never write a whole sentence whose only job
is claiming a source backs the line, and never repeat a generic source banner
on every cell. Anything the report attributes to what the reader said,
decided, or asked for must quote and link their actual message rather than
paraphrasing invented framing.

*Where it turns:* the test is ownership, not familiarity. Never dumb down or
define the reader's own field vocabulary (`cohort`, `canonical`, `attribution`,
`entitlement`), real component names, or product word-list names (`$word-list`
for Poker Skill). Broad source collections that cannot verify a single claim
belong once in an appendix, or off the page entirely.

### 3. Make every status actionable and every number self-contained

Translate tool states into what is true for the work without inventing causes,
approvals, or releases the evidence does not prove (`CLEAN` means "can merge
now", not "shipped"; `BLOCKED` means "cannot merge until the base merges" when
the source shows that cause). Every status gives the named subject, what is
true now, why (cause or blocker), and what happens next or who acts, leading
with the state and cause in a few words so a skimmer sees it immediately
("Blocked: the two mission-event PRs have not shipped."). When several items
share one state and cause, state it once and list them together.

State findings plainly as a colleague would ("there was no broad paywall
outage", not hedged legalisms like "the data does not establish..."), and
qualify once where a limit changes the decision rather than hedging every
line. Write "unknown" or "not checked" only where the reader needs that fact
to act (the cause of a blocker, the owner of a next step, a decision-driving
number). When asking the reader a question, write one plain question with the
choices in words and what each changes, answerable from that paragraph alone.

Give every number its comparison and decision meaning in the same sentence:
rate, raw counts, baseline, and what it means. Put the plain comparison before
derived shares ("Android 20.7%, iOS 55.0%, and most of the difference is
people cancelling", not "cancellations account for 77.4% of the 34.3-point
gap"). Do the arithmetic for the reader, keep decision-level precision ("66
seconds", not "66.253 seconds"), skip percentages on tiny bases ("21 to 29" is
eight people, not "up 38.1%"), and respect statistical meaning (two points or a
snapshot are not a trend; a forecast keeps its anchor date and condition). If
a comparison baseline is missing, send it back to the analysis instead of
patching over it in prose.

*Where it turns:* do not announce missing facts nobody asked about, and do not
editorialize on intent, dramatize expected costs, or scold the reader — report
what was observed and how often, leaving priority judgments to them.

### 4. Keep the report about the business, not about itself

Put everything the reader decides from in the body, including which theories
are ruled out and which remain alive. Move source coverage, as-of timestamps,
and verification method to an appendix or linked working file. Strip process
machinery that adds nothing to a business call: run IDs, model names, which
worker did what, render sizes, file hashes, internal rules applied, what was
suppressed, and self-referential navigation ("earlier", "the previous turn",
"above", "below"). Every page must stand alone.

Preserve every real business fact — number, name, date, finding, decision, and
link. Dropping a fact to make prose tighter fails; inventing a fact the source
does not support fails worse.

*Where it turns:* when a methodological caveat changes how a headline number
must be read (such as partial attribution or an incomplete feed), state that
caveat once right beside the number rather than burying it in the appendix.

### 5. Write plain, varied human prose rather than AI formulas

Keep one idea per sentence and one consistent voice throughout (pick "you" or
the reader's name and stick to it; third person for everyone else; imperatives
for recommendations in a person-labeled row). Vary sentence openings and
structures to fit each fact rather than stamping identical row patterns ("X
should Y") across a table, and bold at most the single line a skimmer cannot
miss — bolding several lines cancels all of them.

Watch for formulaic AI mannerisms that make expert readers stop trusting a
page: inflated filler vocabulary, dramatic negative parallelisms ("not just X,
it's Y"), forced triads, mirrored contrasts, theatrical reveal bridges ("Here
is the real issue"), recap loops, ceremonial closers, or heavy overuse of
stylized punctuation such as em dashes. Fix stiff or padded phrasing by
rewriting the sentence around the concrete fact rather than swapping words
against a mechanical ban list. For Poker Skill public or house-editorial copy,
consult the `fc-authored-copy` skill's `references/editorial-judgment.md` when
available in the workspace.

*Where it turns:* ordinary punctuation — including an occasional dash, colon,
or parenthesis when it genuinely clarifies a sentence — is fine. The aim is
direct, readable human prose, never policing individual punctuation marks or
running mechanical word-replacement rules.

## The test

Read the sentence once, cold. Can you say who did what to what, what is true
now, why, and what happens next, without looking anywhere else on the page?
If not, one of the mechanisms in `references/mechanisms-and-repairs.md` is
in it. Find which one and repair that. Shortening is not a repair; most
failures in this class are already short.

## Workflow

1. Find the reader's question. What decision or check does this artifact
   serve? Write that question down; the top line must answer it. Then ask two
   things of the findings: do they cover what matters to that decision, and
   could somebody act on them, or has an average hidden the group that needs
   acting on?
2. Collect the facts before the words: the plain name of each thing, its
   code or number, its link, the number and its baseline, the time in the
   reader's clock, and for every status its cause and next step. If writing
   a full sentence exposes a fact you do not have (why is it blocked? who
   owns it? which four PRs?), go get it from the source. If it is not
   there and the reader needs it to act, write that it is unknown; if he
   does not, say what you know and stop.
3. Write the top line: one unhedged sentence that carries the message.
   Then the sections, business outcome before initiative before task,
   each heading a message, each first sentence the point.
4. Write multi-item status and comparisons as compact tables (2–4 columns, crisp values/states — never 3-sentence prose blocks stuffed into a cell). Write findings and explanations as short WHAT-first bullets or tight prose with the number beside its comparison.
5. Move method, coverage, run details, and verification to an appendix or a
   separate working file.
6. Run the test on every sentence and cell. Classify each failure by
   mechanism and repair it. Then sweep for bare codes and numbers, arrows and
   slashes standing in for verbs, unlinked references, sentences that only
   cite a source, column headers written as sentences, rows that share one
   repeated shape, unlabeled times, drifting names, formulaic AI phrasing or
   overused dashes, and sentences about the report itself. If the rewrite is
   longer than the original, find what you added that the reader did not need
   and cut it.
7. Read the whole thing once more as the reader: at reading speed, not study
   speed. Where you slowed down, repair again.

## Output expectations

- Author: the finished artifact, in the requested format, following every
  clarity standard above, with method in an appendix.
- Rewrite: the rewritten artifact with every business fact preserved, plus
  a short list (outside the artifact) of facts the source needed and did
  not contain. Only the ones the reader needs to act appear in the text,
  as "unknown". Do not fill gaps by guessing.
- Audit: findings first, each with the exact passage, the mechanism, what the
  reader would have to know or guess, and the repaired sentence when the
  facts allow one.

## Reference map

- `references/mechanisms-and-repairs.md`: the mechanisms that raise parse
  cost, why each costs, and before/after repairs drawn from real reports.
  Read it when a passage fails the test and the fix is not obvious, or
  before auditing.
- `references/reader-and-shapes.md`: the reader profile, both failure edges,
  the calibration between them, and the page shapes that work for reports,
  status tables, numbers, decisions, and appendices. Read it before authoring
  a report from scratch or when unsure how much to explain.
