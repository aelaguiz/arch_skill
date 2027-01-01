---
name: deck-authoring
description: "Build, rebuild, restyle, extend, or revise a Google Slides deck for Amir (Fun Country, Poker Skill) that he can flip through and understand cold, fast: one plain takeaway headline per slide, one new point per slide, a picture under the headline instead of prose, his words instead of invented labels, clean visual user journey flows right up front on any user-facing or feature deck, full section divider slides between every topic, only checked facts, built on the Poker Skill Cobalt template, rendered, and cold-read. Use when asked to make or fix a deck, slides, or presentation, turn a study, plan, or feature into slides, show work visually, or act on deck feedback. Not for words-only report edits ($readable-reports), spreadsheets ($spreadsheet-formatting), HTML pages, or Google Docs."
metadata:
  short-description: "Build decks Amir can flip through and understand cold"
---

# Deck Authoring

Amir opens a deck in the middle of other work, jumps to whatever slide catches
his eye, and reads it cold, often about work he did not watch. From each slide
he keeps one thing, and the headline frames everything under it. Your job is to
decide what that one thing is for every slide, say it simply in his words, and
show it, so that he never has to decode, sort, or picture anything himself. Get
the deck to him fast; he is usually waiting on it.

The test for every slide: he should be able to tell why the slide matters — and
on a decision deck, what you recommend and what you need from him — without
asking you to translate it. When he asks what we learned, show everything you
learned and how it adds up, not a list of verdicts and what to do
([references/deck-shapes.md](references/deck-shapes.md)). If not, keep working
on the explanation.

## The five principles for every slide

1. **The headline is the one thing he should take away, said the way he would
   say it.** If he read only that line, he would know the point and could say
   it back without working anything out. He reads everything under the headline
   through it, so a headline with two findings makes him choose what the
   slide is about, and one he has to decode (a negative to flip, two numbers
   to compare, a share of a share) stops him. A second finding is a second
   slide.
2. **A slide that tells him something new holds one thing.** If a slide needs
   to carry two distinct new points, split it into two slides. A slide he reads
   every day in the same form, like the KPI scorecard, can hold many numbers,
   because he already knows where to look.
3. **Under the headline goes the picture, not a paragraph.** At most one short
   line says what the picture counts, for whom, and over which days. A word
   that explains a number sits beside that number, in a few words.
4. **His words, not yours.** Name everything the way "Writing to Amir" in
   your global instructions says he reads names, taking each name from the
   product's word list (`$word-list` for Poker Skill) or his own messages.
   When neither has a name, say what the user does. Never coin a label, and
   never keep an invented label by defining it — replace it with his words.
5. **A headline that does not fit on one line at the template's 22 points
   (about 65 characters) holds more than one thing.** Cut it to the one
   thing by saying less, never by squeezing more in: a negative, a symbol or
   a stack of qualifiers makes a headline shorter and harder. Never shrink
   the type.

Real headlines from his morning decks, and what to write instead (the first
three are the versions he approved):

| Instead of this | Write this |
| --- | --- |
| 78 in 100 new players never return after day one; 8 in 100 ever hit the energy limit | Most new users leave before the energy gate can sell them Plus |
| AEO: Friday's answers that read our page named us 17 times in 19; the others, never | AI assistants name us only when they read one of our pages |
| Half of first-month money comes in 5 minutes; most lost free weeks go on day one | Two slides: "Nearly all of D30 LTV comes from D0 conversions" and "Most iOS trials that get cancelled are cancelled on D0" |
| No build fell below 97% of days with no failed step Tuesday | Under 3% of users' days hit a failed step on any build Tuesday |
| International iOS installs will bring 34% of what new users pay, vs 20% | International iOS users now bring a third of new users' revenue (up from a fifth goes under it) |
| Three running experiments have a result; two of them convert fewer | The energy gate and Home first experiments cost us conversions |

**Look at the pictures before your first headline in a session.**
[references/bad-and-good.md](references/bad-and-good.md) holds each bad slide
and its good version as images. Open every image with your image-viewing
tool; the headlines alone do not show what a slide with one thing on it looks
like.

## Also true of every deck

- **Fast.** A good deck now beats a perfect one later. Build the smallest deck
  that answers the ask from evidence that already exists, send it, and improve
  it from what he says: making him wait an hour to over-polish a deck he needs
  now hurts more than shipping a clear draft quickly.
- **Every slide reads cold.** Each thing is named in full on the slide where
  it appears. No issue numbers without their plain name, no row or section
  numbers, no "the X" that points to another slide, plan, or conversation. A
  count that stands in for things he must judge or approve ("17 issues",
  "four approvals") points elsewhere too: name them or show them on the
  slide, or drop the number, even when the count cites its source ("17
  release blockers, from the tracker"). A count of a group he only needs the
  size of, or a measurement, stands.
- **Show the thing:** the real screen, ad, listing, chart of real data,
  diagram, or a labeled mock. Never describe a visual in prose when you can
  put the actual image on the slide. He can't judge a mock until he knows what
  it is and where a person meets it: a screen in our app, a page on our
  website, a post or ad on someone else's site, an email. The picture shows
  that by itself, in that place's own frame (a website page in a browser with
  the pokerskill.com address bar), and the slide says it in words ("Mock ·
  pokerskill.com · hand page"). A concept with no home yet is not ready to
  mock: decide where it lives first, from what it is for; that call is usually
  yours. For example, nine concept mocks drawn as free-standing pictures with
  no browser or app frame forced him to guess whether they belonged on the
  website or inside the app before he could judge them. A plan is no
  exception: a plan for work on something he judges by eye shows the real
  screen, tile, or excerpt on each slide about it, even when nothing visible
  should change, because the picture is how he knows what is being touched.
  A plan to rework a game's tiles that shows no tile is not ready.
- **Section divider slides between every topic.** Open every new topic,
  proposal, or phase with a full section divider slide (`tpl_s04` /
  `Slide.divider`), never a kicker change alone (see "Section dividers between
  topics").
- **User-facing and feature decks open on the visual user journeys.** Right
  after the cover, show the clean bird's-eye user journey flows before any
  rationale or comparisons; other decks open with the answer (see "User-facing
  and feature decks"). The headlines, read alone in order, tell the whole story.
- **Every slide is numbered,** cover and dividers included, so he can say
  "slide 14".
- **Compared to what.** Every number is whole the way "Numbers" in "Writing
  to Amir" says, and on a slide its parts sit in the picture or the line
  under the headline. Every proposal shows today beside it.
- **Only what he asked for and doesn't already know,** with nothing important
  left out.
- **Only checked, current facts.** Look things up instead of writing "needs
  checking". Label every mock, estimate, and hypothetical. The cold read in
  the workflow reads for sense, not arithmetic; the numbers get whatever check
  your repository gives them before he sees them.
- **Say what you need from him.** The kicker says what kind of slide it is:
  needs a yes, proposed, shipped, FYI.
- **A Google Slides deck in the Poker Skill Cobalt template,** editable by
  everyone at fun.country. Never a Google Doc, an HTML page, a Claude
  artifact, or a PR when he is the one reviewing it.

## The headline

He reads it first, reads the slide through it, and repeats it. So it carries
the one thing he should take away, as one sentence about one subject, on one
line at full size, said the way he would say it. Not a topic, a slogan, a
clever contrast, or a hypothesis. On a growth deck, lead with the upside.

Write it as you would tell him across the table: the plain sentence a person
says out loud, about what is true and what it means for him, never how you
measured it. Long, tangled titles bury simple news and slow him down across
twenty morning decks — he acts on what he takes from each line, so a headline
he has to decode costs him a stop and can hide the news or say its opposite.
In one morning's decks, "No user at the energy gate told us why they didn't
convert: 0 of 1,288" hid that the app skips the question inside a lesson, and
"No paywall after D0 is my lane's surest way to keep users active" read as if
no paywall works.

The failures come from writing inside your own head and from fitting a full
finding into one line: you found many true things, each feels important, and
they all go in, squeezed. They take a few recurring shapes:

- **Two findings joined by a semicolon or "and".** "78 in 100 new players
  never return after day one; 8 in 100 ever hit the energy limit." The
  slide's real point sat at the end of its third paragraph. Write: "Most new
  users leave before the energy gate can sell them Plus."
- **A negative where the finding is.** Instead of "Sizes that changed after
  the decks were built change no decision", write "Every call stands after
  this morning's late changes". Say what is true; he should never have to
  flip a "no", "none", "nothing" or "neither" to find it. When the news
  really is an absence, say the state it leaves: instead of "No user on
  either 2.1.50 build crashed on its first full day", write "2.1.50 had a
  crash-free first full day on iOS and Android"; instead of "2.1.50 reopened
  none of its 21 fixes on either store", write "All 21 fixes in 2.1.50 are
  holding on iOS and Android". When the answer is not known yet, the
  headline says what we know so far and the slide says what would settle it.
- **How you measured it, instead of what it means.** Instead of "Even our
  cheapest ad costs $25 per trial start, worth $8.89 in 30 days", write
  "Every ad costs about three times what its trial starts bring in".
  A threshold cleared, a share of a share, two raw numbers side by side: do
  the arithmetic for him and say the result; the exact numbers go under the
  headline.
- **The finding with every qualifier attached.** Instead of "The App Review
  paywall fallback costs no checkouts we can see yet", write "Users shown the
  App Review paywall by mistake still checked out"; how many, and that it
  is early, go on the line under it.
- **A phrase only you would use.** "Of the 20 fixes waiting for your merge,
  two cost this week's goals" makes him unpack an odd verb. Write: "Two fixes
  waiting for your merge matter this week." Likewise "Money comes in five
  minutes" hides who did what: "Half of D30 LTV comes from users who convert
  in their first five minutes."
- **A parallel with the second verb dropped.** "Android pays at the limit,
  iPhone holds free." He has to rebuild the second half from the first. Say
  what the comparison means: "AI assistants name us only when they read one
  of our pages", with the 17 of 19 and the 0 of 8 on the slide as evidence.

A comparison on one measure is one point when the comparison is the news:
"More users come back the day after a lesson: 75% against 61%." Say it the
way he would ("twice as often", "a third, up from a fifth") when the raw
numbers would make him do the math. A number belongs in the headline when it
is the point; its counts, baseline, and period go on the slide.

Before you keep a headline, say it out loud as you would to him. If you
would say it differently, write what you would say. If he would have to stop
to work out what it means, it is not done.

When the headline will not fit on one line at 22 points, it holds more than
one thing, or says one thing the hard way. Say less: move the second thing
to its own slide and the qualifiers and numbers onto the slide. Never squeeze
it with a negative, a symbol or a noun stack, never shrink the type, and
never let a builder set it smaller.

## Under the headline

His eye goes from the headline to the picture, and anything between them
competes with the headline. So under it goes the picture, with at most one
short line giving what "Numbers" asks that the picture doesn't show, usually
what it counts, for whom, and over which days ("New users who first opened
Sep 15 to Oct 2"). A word that explains a number sits beside
that number. An explanation that needs a paragraph is either another point,
so another slide, or method, so speaker notes. To check, cover the headline
and the picture and read what is left: if he needs it to get the point, it is
another slide; if not, it goes to the notes.

## Two kinds of slide

He reads a recurring slide by knowing where to look. The KPI scorecard and
other standing data views keep the same rows, order, units, and form every
day, so a change jumps out, and they can hold many numbers because he already
holds the frame. The headline names the one thing that moved most, or simply
what the slide is. Every other slide tells him something new: a finding, a
proposal, an explanation. A morning report is a daily deck, but almost all of
its slides are new each morning. Ask of each slide: would he have seen this
form and these rows yesterday? If not, it holds one thing.

## His words

The names you give things while you work ("free weeks", "next-day return", "a
level") are yours. He meets them cold, has to translate each one, and the
next deck invents another. Before you write headlines, list the things the
deck names and take each name from the product's word list (`$word-list` for
Poker Skill, which holds his decisions and the words decks wrote instead) or the
words in his own messages.

When no source has a name, say what the user does ("users who cancel their
trial on D0"). A metric always carries its horizon and unit, and keeps the
same unit on every slide. When he trips on a word, replace it on every slide;
defining it keeps the word, and he trips on it again.

## The flow

- **Open with what lets him judge cold.** On anything user-facing or
  feature-related, open right after the cover with the clean visual user journey
  flows (below). On all other decks, open with a short version: the answer, the
  recommendation, or his goals as you read them (stated clearly so he can
  correct it right away if it missed his intent), simple enough to act on. When
  he is getting his bearings, the answer is the picture of the whole and
  recommendations wait; when he is running the business from the deck, the
  proposals come first. When the deck has parts, the short version lists each
  part's one-sentence answer, in divider order: what that part achieves, never
  a count of what it holds ("two sets of actions").
- **Separate every topic with a section divider** (below), and point the
  cover's contents at those dividers.
- **Order for the reader, not for the work.** His worry or the answer first,
  a simple picture before the deep dive, a complicated system built up a
  layer per slide so he eases into the architecture instead of hitting the
  full diagram cold, cause before effect, evidence before the proposal. Walk
  him through a product experience in the order a person encounters it, from
  where they arrive (a Google search, an ad, a push) through each screen, so
  he can see it as a real flow end to end.
- **Chain the headlines** by the order of the ideas, never by a word an
  earlier slide set up: he lands on slide 14 without slide 13, so "the same
  gap" names nothing. A total in the short version or on a divider
  reconciles with the figures in the headlines beneath it, in the same units
  and without counting anything twice, with any rounding said.
- **Keep the main story short.** Deep dives, superseded drafts, and sources go
  to the back or an appendix deck; a new research question gets its own deck.

## Section dividers between topics

Amir flips through decks quickly and cold, often jumping mid-deck between other
work. When one topic, proposal, or phase runs straight into the next on
consecutive content slides, the deck turns into an unbroken wall and he has to
stop to work out where one subject ended and the next began. A change in the
small top kicker does not solve this — readers skip kickers.

Put a dedicated section divider slide (`tpl_s04` / `Slide.divider`) before
every distinct topic, proposal, move, or section shift after the Slide-2
opening (never insert a divider ahead of Slide 2): its number, its plain name,
one sentence on what that part covers or answers, and its slides with page
numbers. Split a long section into subsections with their own dividers when the
subject shifts inside it. This holds for short and medium multi-topic decks
just as much as long ones — whenever a deck moves from the user journeys into
screen-by-screen detail, from findings into recommendations, from one proposal
to the next, or from the main story into supporting numbers, open the new topic
with a divider.

*Where it turns:* only a genuinely single-topic short deck that makes one
unbroken argument (such as a compact single-ask sign-off deck on one subject,
or a single-screen Today-vs-Proposed comparison) skips dividers, because there
is no topic change to mark. Read "A sign-off deck" in
[references/deck-shapes.md](references/deck-shapes.md).

## User-facing and feature decks: user journeys up front

Whenever a deck covers anything user-facing or feature-related — a new feature,
UI change, flow redesign, onboarding, paywall, or web or app experience — Amir
judges the proposal by seeing what a person actually goes through end to end,
cold. Opening with prose summaries, meeting history, comparisons to earlier
options he no longer remembers, or a one-screen-per-slide text walkthrough
forces him to reconstruct the experience in his head before he can react.

Open right after the cover with a clean **user journey section** that gives a
bird's-eye view he can flip straight through:

- **Flows as visual strips, not screen-by-screen text.** Show each user journey
  (or each natural stage of a long journey) on one slide as a clean horizontal
  strip of real or mocked screens in left-to-right tap order, connected by
  arrows, with only short few-word labels and minimal text. Keep every screen
  large enough to read cleanly — split a long journey at a natural break across
  consecutive flow slides rather than shrinking screens into tiny thumbnails or
  stacking two crowded rows of tiny phones.
- **Make what changes unmistakable.** When modifying an existing flow, make
  Today vs. Proposed scannable at a glance (paired flows or clear, restrained
  visual callouts on what changed) instead of making him play
  spot-the-difference.
- **Nothing extraneous in front of it.** Keep the opening journey section clean
  of comparisons to dead options, earlier rounds, or how you narrowed to this
  recommendation. Put screen-by-screen full-height diffs and edge states, why
  this beat alternatives, economics, test math, and implementation details in
  their own sections *after* the user journey, each opened by a section divider.
- For Poker Skill, follow `PROC-2` Gate 2 for visual diff callouts, case-study
  grounding, and finished design-process mocks.

*Where it turns:* a focused single-screen tweak or copy edit that adds no
screens and changes nothing before or after it does not need a manufactured
multi-step journey — open directly on a full-height Today-beside-Proposed frame
with a clean, restrained visual callout on what changed. Decks that are not
user-facing (financial reviews, backend architecture, KPI scorecards, pure
market research) open with the answer or short version instead.

A deck on how something works inside, such as an engine or a model, isn't
user-facing either, even when the thing runs in our app. Asked for a
walkthrough of how our chess AI works, an agent opened on the app's screens and
gave the engineering one slide. Amir sent it back: the question was about the
engineering and the AI, not how the product works. Show the parts, what goes
into each and what comes out, and how well it does, under the names an engineer
would use.

## The slide

- **Kicker:** the section, plus the status when the slide asks for something
  ("Needs your yes", "Proposed", "Concept", "Shipped", "FYI"). Readers skip
  it, so the headline stands without it.
- **One picture, chosen for what the slide means:** the real screen or a strip
  of them in journey order; today beside the proposal, labeled as a mock; a
  chart of real data with its baseline; one big number when one fact decides
  the question; a plain native table for exact values, or for us beside
  others (a column each, ours first, a row per dimension); a native diagram
  for a loop or mechanism; an illustration for a strategic idea. Vary the form
  across unlike ideas; a run of identical layouts makes the eye glaze over so
  slides blend together. When a number or a row changes, make the change large
  and colored and dim the rest; how a change on a screen is marked follows the
  product's journey guidance (for Poker Skill, `$pod-system`'s
  `references/processes-roadmaps-plans-procedures-people.md` and `PROC-2`,
  "Prepare a user-facing feature for Amir's review").
- **Words:** short lines that each make sense alone, as sentences. Plain is
  not short: a change slide he accepted had one sentence each for today,
  after, why, who, and when, each beside its label.
- **Speaker notes:** sources, definitions, method, and caveats, plus one
  sources slide at the back. Nothing he needs for the point lives only there.
- **Off the slide:** owners, specs, timelines, build status on a
  future-facing deck, recaps of his own material, questions he didn't ask,
  caveat footers and hedges, stale bugs, and the past when today is the
  evidence.

Density, length, and verdicts change with the reader and the deck's job. Read
[references/deck-shapes.md](references/deck-shapes.md) before outlining when
the deck is about what we learned (research), is meant to orient him on
something new, is for someone other than Amir, or is a type new to you.

## Workflow

1. **Find the question.** Read his ask word for word: the reader, what the
   deck is for, and the decision or understanding it should produce. Read the
   study's summary first, then the evidence behind your slides and any
   feedback log for this deck. Ask one short question only if the ask is
   genuinely ambiguous. His corrections from other days on the same subject
   bind this deck too: a report card deck once argued from the comparison
   with chess.com's game review that he had decided against two weeks earlier.
2. **Use the evidence that exists:** numbers with their baselines, read from
   the project's record where it keeps one (Poker Skill: `pd read N-…`), real
   screens, and mocks from the study and the PRs that built the feature.
   Check a time-sensitive status claim against the live system. A mock a
   slide needs and nobody has made comes from wherever the product makes its
   mocks (for Poker Skill, `$pod-system`'s product journey guidance in
   `references/processes-roadmaps-plans-procedures-people.md` and `PROC-2`).
3. **Write the headline outline.** If you have not opened the images in
   [references/bad-and-good.md](references/bad-and-good.md) this session, do
   it now. List the things the deck names and settle each name. Then write the
   cover, the opening (for anything user-facing or feature-related, the clean
   visual user journey flow slides right after the cover before any rationale
   or comparisons; for other decks, the short version), a dedicated section
   divider slide before every distinct topic or phase, and one headline per
   slide: the one thing he takes away from that slide, in his words, on one
   line. A slide with two things becomes two slides here, before anything is
   built. Read the headlines alone, in order, aloud as you would say them to
   him, and fix them until they tell the story in plain sentences he would use.
   Make each content slide's headline something that slide can prove on its
   own. On a deck he is co-authoring, build the front from his words and leave
   later slides as titled placeholders until he settles it.
4. **Make each slide.** Pick its picture, write the one line under the
   headline, and put sources in the notes. Use `$readable-reports` for prose:
   speaker notes, the message that sends the deck, and any sentences a slide
   needs. Its rule that a number arrives with its comparison is met by the
   picture and the line under the headline, never by packing the headline.
   When a slide is hard to get right, read
   [references/examples.md](references/examples.md).
5. **Build it on the Cobalt template.** Read
   [references/cobalt-google-slides.md](references/cobalt-google-slides.md)
   before the first build and whenever a build fails. For Poker Skill, real
   screenshots of other companies' apps, ads or published charts for an
   evidence slide are gathered as psbrain's `knowledge/published-screenshots.md`
   says.
6. **Render and look.** Read each slide at full size. A headline that wraps,
   or that a builder set below 22 points, holds two things: cut it. A block of
   text under the headline or a number that runs past a short line is a
   paragraph: make it another slide or move it to the notes. Then look at the
   deck as a contact sheet: check that every topic shift opens with a full
   section divider slide (not just a kicker change), that any user-facing or
   feature deck opens right after the cover on readable bird's-eye visual user
   journey flows (never preamble, comparisons to past options, text
   walkthroughs, or tiny unreadable thumbnails), and that no layout repeats
   across unlike ideas. On a single-topic sign-off deck without dividers, also
   check that no slide argues again what an earlier one proved.
7. **Cold read.** Read `../_shared/agent-orchestration-policy.md`, then start
   a clean reviewer with none of your context, on the model and level
   `$model-routing` gives a cold read unless he named another, and apply
   `$prompt-authoring` to its brief. Give it his ask verbatim, every message of
   his about this from the first one on, and the rendered slide images, nothing
   else. Ask it to read the deck as a busy founder seeing it for the first
   time, answering four questions per slide and three checks across the whole
   deck:
   1. In one sentence, what is this slide's one point?
   2. Does the headline say that point, and only that point, as plainly as
      your sentence?
   3. Which words, names, numbers or sentences would the founder of this app
      not say himself, or could not resolve from this slide alone, including
      a count of things the slide never names or shows?
   4. What text could go without losing the point, including any line that
      narrates how the deck was made?
   5. **Section dividers:** does every shift to a new topic, proposal, or phase
      open with a dedicated section divider slide (not just a kicker change),
      except on a genuinely single-topic short deck?
   6. **User-facing decks:** if this deck covers anything user-facing or
      feature-related, does it open right after the cover with clean, readable
      bird's-eye visual user journey flows (or a Today-beside-Proposed frame
      for a single-screen tweak), free of preamble, screen-by-screen text
      walkthroughs, or references to past options?
   7. **What he asked for:** with the slides in mind, go back through his
      messages one at a time. What was he after that this deck doesn't give
      him, and what is in it that he never asked for?

   Start with what it says he asked for and didn't get. By now you can't see
   that yourself, and a deck that reads perfectly can still miss it, so put it
   right before you polish a word.

   The rest of its answers are the places a reader had to work, not a verdict;
   it is more patient than he is and does not know his product. Where its
   one-sentence point is plainer than your headline, that sentence is usually the better
   headline. Fix each place by cutting, splitting the slide, or replacing a
   word with his. Never fix one by adding a definition, a count, or a caveat:
   the slide gets denser, and he still stops at the first word he would not
   say himself. Whether a sentence is true about the app is yours to check.
   Avoid spinning on extra review rounds for wording polish — once targeted
   fixes are rendered and verified, ship the deck so he is not left waiting.
   *Where it turns:* if fixes triggered a structural rewrite that changed the
   deck's argument, split major sections, or altered the visual flow, run a
   focused second check on the rewritten slides so structural breaks do not
   reach him unchecked.
8. **Deliver.** Send the link with one or two sentences: what the deck
   answers, what you need from him, and anything still rough. Keep the
   builder or spec, images, and a feedback log file next to the work.

## When he gives feedback

- He usually dictates while he flips through: a live read, not a list of
  edits. Words he reads off a slide are yours coming back, not his decision.
  He reports the first thing that stopped him and may not have read the rest.
  Dictation garbles names, drops a "not", and drifts his slide numbers, so
  match by sense and mark your guesses when you say it back.
- If he asks a question, answer it before touching the deck. For more than a
  small fix, say back what you heard before editing.
- Change what he named, as far as it reaches. A decision he makes changes
  every slide that states it. A slide he could not read usually shows a habit
  of yours (a made-up word, two findings in one headline, a result with no
  setup): fix it on every slide, and in every sibling deck built the same way,
  since a cause one deck shows is usually in the others (in one evening's six
  proposal decks, the same lessons-only count turned up in several). A note
  about taste applies only to its slide.
- Read the live deck before every rebuild. Never overwrite or delete his
  edits or slides you didn't make, and keep his order. Rebuild only what
  changed and send it back fast.
- Keep the feedback log as a file, newest round first: his words, your
  reading, what changed.
- When a correction should change every future deck, fold it into what this
  skill already teaches, as an intuition with examples, using
  `$intuition-building`.

## References

- [references/bad-and-good.md](references/bad-and-good.md): real bad slides
  from his morning decks beside the good versions he approved, as images.
- [references/examples.md](references/examples.md): more real before-and-after
  slides with why each failed and how it was fixed.
- [references/deck-shapes.md](references/deck-shapes.md): density, length,
  order, and verdicts by audience and deck type.
- [references/cobalt-google-slides.md](references/cobalt-google-slides.md):
  the template, build tools, rendering, and Slides API traps.
- [references/cobalt-builder-traps.md](references/cobalt-builder-traps.md):
  the full traps of psbrain's Cobalt builders, with the evidence behind each.
- `../_shared/agent-orchestration-policy.md`: read before starting the cold
  reader or any helper agent.
