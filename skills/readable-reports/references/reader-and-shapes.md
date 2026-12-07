# The Reader And The Shapes He Accepts

## Who is reading

A senior engineer and the company's CEO. He built much of the system, yet he
does not hold yesterday's plan, an agent's session, or an earlier draft in
working memory when he opens a page. Every report and slide has to be
self-contained in plain English as if he is arriving cold from unrelated work.

He wants the plain sentence about what happened first and the exact technical
term second — once a change is stated clearly (for example, explaining a pair
of incompatible builds in plain English), he maps it straight onto the
engineering reality without needing technical terms defined.

He reads to decide, not to admire coverage or audit receipts: lead with the
direct takeaway, surface any decision-changing caveat immediately instead of
burying it under pages of buildup, and state plainly what stands between today
and done.

## The two edges

Both failure modes get rejected. Good prose avoids both at once.

**Too dense (writer-coded):**
- Dropping bare internal labels like `W3` into prose forces the reader to stop
  and ask what the label means.
- Shortness alone never fixes density: a 54-word status post full of private
  shorthand and compressed clauses still fails to parse.
- Writing in internal pipeline jargon rather than user-facing behavior forces
  the reader to reconstruct what users actually see.
- Automated Slack alerts written in raw system telemetry read like machine
  logs rather than human status.

**Too simple (talking down):**
- Stripping real technical component names down to generic placeholders like
  "App" and "Analytics" over-corrects and talks down to an engineering
  founder.
- Explaining elementary engineering or product concepts (defining how a pull
  request or a funnel works) wastes attention.
- Framing obvious facts as profound insights before delivering the actual
  finding undermines trust.

**Both at once (the usual agent failure):**
- Piling up method history and obvious context while leaving out the one
  load-bearing business fact simultaneously over-explains and under-explains.

The calibration that follows:

| Never explain or define | Always name |
|---|---|
| what a pull request, CI, staging, a cohort, a rate, a flag, or a deploy is | which pull request, what it changes, and its link |
| his field's terms (canonical, attribution, entitlement) and his names for his product's things, which its word list holds | which two systems disagree, by how much, for which period |
| how attribution or a funnel works in general | the baseline the number is compared to |
| the field | the writer's private labels: a minted code, a wave or worker label, a tool's state word, a session-local noun ("root", "children", "the reset"), a coined metaphor |

The line is ownership: his world's words need no help; the writer's process
words need replacing. Keep the real component names. Simplify the sentence
and the pacing, not the vocabulary of the field. Never make it wordier.

## Examples that landed cleanly

- **A direct answer with zero filler:** "Direct answer: Yes, the Fully
  Activated source is refreshing again. All three lookalike rings are
  Active/Normal. Only Android 0-1% is currently delivering. All performance
  analysis has been removed." One direct answer, three concrete facts,
  nothing else.
- **Short, human ownership:** "You're right, that's a crash on our side and
  it's in our logs. Fix is in flight, probably out tomorrow. Sorry about that
  one." Chosen over longer, more hedged drafts.
- **Plain phrasing over coined labels:** replacing a session-invented label
  with a plain clause immediately unblocked approval on the next revision.
- **Observation plus frequency, without guessing intent:** reporting both what
  was seen in the data and how frequently it occurs gives the reader useful
  signal without editorializing about why or lecturing on intent.

## Shapes that work

**One unhedged sentence on top.** Open with a single unmistakable top-level
directive or takeaway in plain, direct language, with supporting tables below
it. Lead with the message rather than drama: a bad number enters afterward as
the priced cost of the story, not as a sensationalized opener.

**Business outcome first, initiative second, tasks last.** Organize simple
tables around the top-level business outcome and initiative first, putting
execution tasks underneath rather than opening with a flat list of chores.

**Tables for the status of many things.** Keep every cell crisp and scannable — a short state, number, or 5–8 word phrase, never a 3-sentence paragraph crammed into a cell. Put any longer cause or context in a short bullet below the table or in a linked note so the table stays glanceable on a phone.

**Numbered steps for plans; numbered answers to numbered questions.** Keep
plans easy to follow in ordered steps so the reader can refer to any step by
number.

**Method at the bottom or in a separate file.** Put the substance and process
up top and place sample outputs or methodology at the bottom, keeping the
structure stable across recurring editions rather than churning the layout.

**Time tables and direction.** Weeks or months run across the top with newest
on the left and metrics as rows. Vertical lists run newest first. Charts flow
left to right in time.

**Decisions.** Ask one plain question with the two or three real choices in
words and what each one changes. Anything more convoluted leaves the reader
wondering what decision is actually being requested.

## A status row, built to the shape

Subject, state, cause, next or owner, one clock, every reference a link:

"Natasha (lifecycle for missions and Play). Her push audience is cleaned and
the broken mission triggers are identified. She is blocked because the two
pull requests that send mission events to Customer.io
([psmobile #4792](https://github.com/funcountry/psmobile/pull/4792) and
[#4807](https://github.com/funcountry/psmobile/pull/4807)) have not changed
since September 2. Next: the backend owner finishes those two, then she
connects the journeys in the next test build."

## A number, built to the shape

Rate, counts, baseline, meaning, one sentence:

"For every ad dollar spent the week of August 17, we got back 6.7 cents
within 7 days ($404 on $6,064). That is the best week-one return in six
weeks, and still far below break-even; older weeks ran 0.5 to 8.8 cents."

## An honest unknown, built to the shape

"p95 latency is up 40 percent since Tuesday. Cause unknown; Dana is
investigating and will report Friday."

The reader can trust silence when every exception is written like this.

## A status table, built to the shape

Column headers are labels. Each cell is one to three short sentences. Sources
ride on the fact or sit in a bare tail. No row opens the way the last one did.

| Person | Where it stands | Next |
|---|---|---|
| Natasha | Push audience cleaned; broken mission triggers found. Blocked: the two PRs that send mission events to Customer.io ([#4792](https://github.com/funcountry/psmobile/pull/4792), [#4807](https://github.com/funcountry/psmobile/pull/4807)) have not changed since September 2. | Backend owner finishes both PRs; she connects the journeys in the next test build. |
| Joey | The mission bar ([#4780](https://github.com/funcountry/psmobile/pull/4780)) is in 2.1.41. The five-hand Play vs AI mission ([#4859](https://github.com/funcountry/psmobile/pull/4859)) merged September 3 but missed that release branch. | Finish Home's next-action path; carry the merged mission into the next release. |
| Phil | Two video variants delivered September 3 ([Slack](https://app.slack.com/archives/C0BAXM3CS5U/p1788449121034809)); script 2's concept still unfinished. Media files not checked. | Finish the existing cut and hand Tim placement-ready files before starting another concept. |

## A table of numbers, built to the shape

One sentence says what the numbers show. The grid holds the numbers, with
units in the header. Nobody turns "73 of 353" into a sentence four times.

Android converts far fewer checkout starts than iOS, and the gap is almost
all cancellations, not errors.

| Platform | Starts | Purchased | Cancelled | Error | Unresolved |
|---|---|---|---|---|---|
| Android | 353 | 73 (20.7%) | 232 (65.7%) | 17 (4.8%) | 31 (8.8%) |
| iOS | 222 | 122 (55.0%) | 87 (39.2%) | 4 (1.8%) | 9 (4.1%) |

## A model daily update

An automated morning Slack update (August 11, 2026) that landed cleanly as a
human-readable report worth reading every morning:

> **Daily update: app + revenue health** (automated morning sweep; full detail in the link at the bottom)
>
> **Releases:** Android 2.1.38 is live at 100%. iOS 2.1.38 is waiting in Apple review. Last night's backend deploy went out clean.
>
> **What got fixed:**
> - The Meta purchase-signal outage is over. Subscribe events went 5 for 5 with zero failures on the first full day after the backend deploy, after weeks of losing more than a third of them.
> - The Android bug that dropped purchase records got its first real-world proof of the fix: the first purchase on 2.1.38 recorded correctly. The 15 users it hit were all on free trials: everyone got their Plus access, nobody lost money, we only lost analytics events.
> - The two big telemetry bugs (event-queue drops, Meta identity errors) are both at zero on the new Android build. iOS gets these fixes when 2.1.38 clears review.
>
> **Needs a human:**
> - Two users reported the same lesson card shows pocket 8s in the image while the text says 9s ("HJ vs UTG Caller", traps-and-limp-raises lesson). Nobody has filed an issue yet. Someone should open that playable and check text vs image, about 5 minutes.
> - The warehouse transform failed its last two runs today. This morning's numbers were built before the failures so they're good, but if tomorrow morning's run also fails, dashboards go stale.
>
> **Trend worth knowing:** search clicks are up 72% on a twelfth straight weekly climb, but website visits still barely convert to installs (2.7%) and web has produced zero paying users.

What it does: four labeled blocks a skimmer can stop after. Every bullet is
a full sentence with the number, the comparison ("after weeks of losing more
than a third of them"), and the consequence ("nobody lost money, we only
lost analytics events"). His own vocabulary (Plus, backend deploy, warehouse
transform, purchase-signal) used without definition. Each ask names the
action and its cost ("about 5 minutes"). Nothing about how the report was
made except one parenthetical. On a surface with links, every release, bug,
and lesson named here would also be a link.
