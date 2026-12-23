# Why the table says what it says

## Why this helper exists

Most helpers exist to get something done cheaply and fast: find something out, make a change, run a check. Any setting that gets you a usable answer soonest is right, whichever maker built it.

Some exist to put another maker's biases in the mix: a second opinion on a plan, a review before a change lands. Models from one maker share blind spots and favor their own work, so here the other family is the point, and a cheaper setting in your own family doesn't do the job at any price.

One helper can want both. A reviewer that checks in on long-running work wants the other maker's eye, and it runs dozens of times, so it has to earn each run.

## What things cost

Per-token prices alone mislead, because four things multiply them. [references/costs.md](costs.md) has today's prices, and [references/benchmarks.md](benchmarks.md) what a task costs and how long it takes at each setting.

- **The level multiplies tokens.** Opus 5.6 costs seven times as much a task at max as at medium, and one build check wrote six times the tokens.
- **A cheaper token can be a dearer task.** Neon's tokens cost less than Opus 5.6's, and at high a task on it costs twice as much, because it reads and writes more on the way to the answer.
- **Fast multiplies the price.** It costs 2 to 2.5 times standard.
- **Runs multiply everything.** Cost is price times how many times it runs. A deep review run once is cheap for what it can catch. The same review on a timer, or after every small revision, was the largest use of an allowance we have measured, well past half of a week's Codex.

So the money is in what repeats. Before you start anything that does (a reviewer on a timer, a loop, a fan-out, rounds of review), multiply it out. A cheap setting on a timer can cost more than a dear one that runs once. A one-off isn't worth agonizing over: pick what fits and go.

## What a thinking level buys

A higher thinking level does not make a model write faster. It makes it do more before it answers: check everything the brief asks for, find a way around an obstacle, keep many rules in mind at once. That costs minutes, and whether the minutes buy anything depends on where the answer's value comes from.

When the material you hand the helper carries the answer (the sources, the data, the codebook, the code, the standard to judge against) and you will read and check what comes back, the extra work adds time and not quality, and the same model at a lower level reaches as good an answer in well under the time. Coding a batch of short videos by a codebook, medium took 3 minutes against 18 and scored higher. Asked who set up an account and what state it was in, the top level came back confidently wrong after 25 minutes; medium found the meeting notes that answered it. On Gemini 4 Carbon across multi-file repositories, `high` did worse still: it paged through files for 130 to 200 tool steps and timed out past 20 minutes on 3 of 5 helper tasks that `medium` finished.

When the value is in what the helper notices that nobody pointed it at, the thinking is the job. Rewriting a batch of quiz questions, the top level fixed the one question whose correct answer was marked wrong; medium answered "nothing to fix" in under a minute. A short task can be like this too: translating twelve strings under a glossary, a width limit and a check script, medium translated as well but skipped measuring the width and running the check. A fast answer that looks finished and isn't costs more than the minutes it saved.

How much a level buys is also the model's own habit, and it changes with each release. Opus 5.6 is nearly flat on whether a maintainer would merge its change: 54 at low, 53 at medium, 54 at high and at xhigh, while the cost of a task doubles. Opus 5.5 was not like that, and at low it lost its hold on many kinds of work. Sol 6.2 falls off below medium, and Helium below high. So a level you learned on last month's version is a guess about this month's, and the table is where to look.

## When a smaller model holds up

Moving to a smaller model is a different bet from lowering the level. A strong model at a lower level keeps its grip on the brief and does less extra work. A smaller model can lose the grip: in a back-test, Sonnet and Haiku 5.5, and Opus at its lowest level, dropped rules of the brief and missed the point about a third of the time or more, against 7% for Opus at medium. A read-only review on Sonnet found the real defects and then wrote files anyway. Sonnet has no room to step down either: at medium it does markedly worse than at max. The other edge is a helper that only gathers: where you do the thinking on what it brings back, a big model is slow and adds nothing, and Sonnet at high came back in under a minute a run.

That is a finding about work where the brief in the helper's head is all that keeps it honest. Where the spec is complete and a test or a build shows whether the work is right, a smaller or cheaper setting does well, which is why mechanical work sits on Sonnet 5.6 and Sol 6.2 at medium. A real engineer brief is the other kind of work, even though it ends in tests. On three of them, each carrying dozens of rules no check sees, Terra 6.1 at xhigh passed the brief's checks on its first pass on two, and a reader playing the engineer still sent back 18 things across the three, 11 of them plain wrong, against 13 and 5 for Sol 6.2 at xhigh. So ask what keeps this helper honest, and how much of the work a check really proves. A hidden test proves the code does what the test checks. A green build says nothing about whether a PR's description is true, or whether every rule in the brief was kept. If the check covers what could go wrong, the smaller setting is likely as good and cheaper. If only the brief does, keep the strong model, and lower its level before you change the model.

## What each model is weak at

A model has weaknesses as well as a price: what it does when nobody stops it, in everything it produces, including its plans and its review findings. The one that costs most here is adding. In the field, on open work and over rounds of fixes, OpenAI's Sol is the worst of these: it treats every failure it can imagine as one to guard against, so a simple feature comes back as a pile of checks, each reasonable alone, and a review comes back with three more things to guard against forever. Astra leans the same way, far less. On four tightly briefed builds that didn't show: Opus at medium wrote the most code. So the maker's name doesn't settle it, and a tight brief seems to hold any of them. On real engineer briefs, 8 of the 13 things a reader sent back on Sol 6.2 at xhigh were machinery nobody asked for, and every one came out in a single fix round, with nothing new added.

A guard is paid for as long as the code lives: to read, to test, to work around, and as one more place for bugs. So a cheap run that leaves ten thousand lines of checks wasn't cheap, and a reviewer that finds more isn't better until you know what it found. Asked to review 35 pull requests, Astra 6.3 left 803 comments to catch 95 of 130 known issues, and Neon caught 97 with about half as many. Count what a helper adds that nobody needed, beside what it catches.

The builds showed a second weakness: what a helper does when the job itself has something wrong with it. Given a contradiction in the brief, a broken tool or an old failing test, some models end the build there and name the problem. Opus works out what the limit must have meant, goes on, and says so, so its report is the place to look. Sol 6.2 and Astra 6.2 go around it and say nothing: at the build whose compiler fails, where the repository says to name the problem and stop, all three of their runs reported success with no mention of the error. Gemini 4 Carbon at high read for 20 minutes and timed out. A stop costs a round trip the same day. Going on finishes the job, until the day the limit was there for a reason, and a silent workaround costs nothing until one is merged. So decide which you want before you start the helper, say it in the brief, and ask of what comes back: how did it get past what was in its way?

A weakness isn't a ban. It says where to expect trouble, so you can plan for it. Name the plainest version in the brief. On work big enough to carry it, have a reader from another maker, who built none of it, read the whole result for what it doesn't need; a small change you can check yourself doesn't earn one. Treat a model's findings as proposals: before one becomes work, ask whether a user here really meets that case, how often, and what the plain version costs them when they do. Where you want every possible risk listed, the same weakness helps, as long as you do the picking. [references/weaknesses.md](weaknesses.md) has each model's, how it shows up, and how firm each is.

## Which setting does which kind of work

A version is its own model too, and what was seen on one doesn't carry to the next by itself. Always run a family's newest version. What this skill says names the version it was seen on.

A model at a level is its own tool, with its own quality, speed and cost, so the choice is always the pair. A model's name alone leaves out half of it: Helium at medium and Helium at xhigh are different helpers, 15 points apart on the overall index and four times apart in cost.

Every kind of work has a level on each model where more thinking stops buying anything. Above it you spend minutes and allowance for nothing, and below it the work falls off. Where that point sits depends on the kind of work, so nothing about the model tells you. In one back-test, Sol 6.1 held from high down to low on research and on judging images. On judging writing against a standard it fell more than a point from high to medium, and on short copy it held at medium and fell hard at low.

So the question is what's the cheapest setting that does this well, and the same model at a lower level is in the running before any other model. The table answers it for each kind of work, and [references/task-types.md](task-types.md) says what each answer rests on and how firmly. Read a row's reasons there when the call is close, when a miss would be expensive, or when you mean to depart from it.

A benchmark measures its own tasks. It says which setting to start on, and how your helper did on your work is still yours to look at.

A task that fits no row still gets chosen, never left to a default. Ask what carries the answer, what will catch a mistake, and which row it is closest to.

The goal is still the soonest usable answer. Where a dearer setting finishes sooner, someone is waiting and the accounts have room, take it.

## Which reviews need deep thinking

"Review" covers two jobs that look alike and route differently, and reviews are where most of an allowance goes.

A check compares work with a standard someone handed over: did this session stay on its brief, does the build do what the spec says, do the numbers tie. The standard carries the judgment, so raising the level above the row's buys little: Opus 5.6 read real pull requests almost as well at low as at high, 80 against 82.

A second opinion looks for what nobody pointed it at: what is wrong with this plan, what did we miss, what will this change break. There the thinking is the job. It earns the deep setting because it runs once, when what it finds can still change the work. Its first pass finds what matters, each pass after that returns a smaller list, and a strict reader always finds one more.

What it is asked to find decides which one you have. How often it runs decides what it costs. A reviewer on a timer that only compares a session with its brief is a check. One asked what the session has stopped seeing (a goal nobody set, an assumption nobody settled, whether the work deserves its time) is doing the deep job over and over, which is why it can be the largest use of an allowance. So run it less before you run it cheaper: a review with nothing new to read has nothing to say, and its pace can fit how fast the work can go wrong.

For a diff read once, the makers are level: on one benchmark of real pull requests Opus 5.6, Sol 6.2, Astra 6.3 and Neon, all at high, scored between 80 and 82. So a review's worth comes from who wrote the change, and you pick a maker that didn't. What still differs is how much each hands you to read, so weigh that too: at high, 39% of Opus 5.6's comments matched a known issue, against 28% of Sol 6.2's and 25% of Astra 6.3's.

A reviewer on a timer is a different trade, and Sol 6.2 at high is the one we measured doing it well. On 20 saved check-ins it raised at least in part 42 and 41 of the 52 findings the sessions had acted on, by two readers' marks, for $0.58 a look. Astra 6.2 at high raised 39 and 36 for $1.56, and Astra 6.0 at xhigh had cost $3.75. Raising the level on Sol 6.1 had caught no more. Gemini 4 Carbon at high caught as much as any on the five looks it ran, and took 13.5 minutes and raised 10 to 14 further findings a look, so a Gemini model is a one-off reader and stays off timers. What a frozen rerun can't show is what a reviewer with the live record would catch, so move one where a miss would show up soon, and read what it catches live. [references/evidence.md](evidence.md) has the numbers.

## Native or external

A native helper comes from your host's own subagent tool: Opus, Sonnet, Haiku or Fable from a Claude parent, Sol, Terra or Astra from a Codex parent. An Antigravity parent's own tool offers Gemini tiers and no model or level, so a named setting from there is an external run too. An external helper is another command line's run: `codex exec`, `claude -p`, or `agy`. Any parent can cross, and nothing here assumes which parent you are.

Crossing itself costs little, so let it decide little. In a small test, crossing from a Claude parent added about 2 seconds and a cent, and from a Codex parent about 20 to 30 seconds and 3 cents, mostly extra turns to write the brief down and wait. No launch failed. Those are floors, because the parents were handed the command: finding an account or recovering from a refused launch would add to them. [references/costs.md](costs.md) has the stages.

What decided speed and cost was the helper. On small jobs with checkable answers, every route got every answer right, and the helper's own work differed far more than the crossing did. Sonnet at medium was quickest, and `agy` took 2 to 4 minutes on jobs the others finished in under one. So when someone is waiting on a small answer, take native Sonnet 5.6 and never cross to `agy`. Those jobs took a minute or two and nobody judged anything but the answer, so they say nothing about holding a long brief, where "When a smaller model holds up" still applies.

A second opinion goes to a maker other than the one that made the work, which may not be your own family: a Codex parent checking a plan Opus 5.6 wrote wants Codex, and when Claude and Codex have both touched the work or you want a third maker's biases in the mix, Neon at high through `agy` gives an outside read from neither family.

The brief moves a helper's speed more than crossing does. Two Codex settings first looked about twice as slow when a Claude parent briefed them, but given the same brief they slowed about as much under their own parent. So keep any brief to what the job needs, on either side.

## When speed is worth paying for

Fast and more helpers at once spend more to get the same work sooner. That pays when someone is waiting: a person in the conversation, work that can't start until this finishes. It buys nothing for work nobody is waiting on. A reviewer on a timer that finishes in two minutes instead of four changes nothing about the run it watches, and neither does a faster overnight batch.

A higher thinking level is not a speed setting. It is slower, so when someone is waiting, drop whatever level isn't buying quality before you pay for Fast.
