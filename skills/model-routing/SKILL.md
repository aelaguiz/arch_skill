---
name: model-routing
description: "Required before you start any helper, from a Claude, Codex or Antigravity parent (a subagent, a `claude -p`, `codex exec` or `agy` run, a worker a skill or script launches, a reviewer on a timer), and before you write code or do other work yourself that a brief could carry. Its first screen is the answer: every helper gets a model and a thinking level from a table set by published benchmarks, with a Claude, Codex and Gemini setting for each kind of work and who goes first (a build starts on Opus 5.6 at low; mechanical work that ends in a check goes to Sonnet 5.6 or Sol 6.2 at medium), and what a helper builds is read before it counts. The rest teaches why: what a level buys and costs, each model's weaknesses, which reviews need deep thinking, and whose pick wins. Use when you set a helper's model or effort, write a skill or brief that starts helpers, or are asked which model fits some work. Not for whether to delegate, a session someone else started, or a model an application's code calls."
metadata:
  short-description: "Choose every helper's model and thinking level"
---

# Model Routing

## Start here

This skill is the instruction the helper tool's model and level fields wait for. Every helper you start gets both. Left blank, it runs at your own setting, the dearest you have.

Your own model and level were chosen for the judgment your role exists for. Spend them there. For anything else you are about to do or hand over, ask one thing: **could you write down what done looks like, and will something check what comes back** (a test, a build, a script, your own read)?

- **Yes, and it is code**: it goes to a helper, whichever model you are. A build someone will merge (one piece or several parts from a spec) starts on Opus 5.6 at low, or at high when most of what the brief asks for would pass its tests while broken (wording, naming, what not to touch). Asked whether a maintainer would merge the change, the benchmark gives it 54, within a point of every level above, and gives Sol 6.2 at xhigh, its backup, 40. Mechanical work that ends in a check (a rebase, a rerun, a sweep, a well-defined fix) goes to Sonnet 5.6 or Sol 6.2, both at medium. This holds when you were about to write the code yourself: write the brief instead. How to start it is under the table.
- **Yes, and it is not code** (gather, recount, check against sources, label, research from documents): the row below, at the level it names, a test plan walked on a device included. A look you need back inside a minute takes Sonnet 5.6 at medium, whatever the pools show.
- **No.** Its value is what it notices that nobody pointed at, the spec still has open calls, a passing check would not show it is right, or a miss reaches money, players or a number someone acts on. Keep it strong: do it yourself, or give it to whoever its row puts first, at high or above (Opus where the row says Sonnet). A second opinion on your own work goes to another maker.
- **It is smaller than its brief** (a line or two in code you already hold, a lookup with a known target): do it yourself.

**Which column.** Where a row's "Goes first" names a maker, start there. Where it says "room", Claude's and Codex's settings do that work about as well as each other, so what decides is whose accounts can spare it, and that moves by the hour: `pd pace` prints "Most room first", and you take whichever of those two comes earlier there, or Codex when you can't get that line. Where a row says "Codex or Gemini", either will do, and Codex is the quicker when someone is waiting. Otherwise use Gemini when you want an outside read from neither of the other two makers. On a "room" row its column says what to run when someone has asked for Gemini. Its accounts often look the emptiest, and that is no reason to go there: a Gemini run often takes about twice as long, and its launches have failed more often. A pool with no room left is under "When one family has no room".

**What a helper builds is a proposal, and you read it before it counts.** OpenAI's models guard against every failure they can imagine, each guard looking responsible alone, and Opus writes more code than the others for the same job. So the brief names the plainest version that does the job and says to add nothing past it. When the work comes back, read the whole diff (not just the test result) for unneeded machinery (a check, retry, fallback, option, flag or abstraction for a case no user here meets) alongside correctness, and against the brief, since a low level is where a rule of a long brief gets dropped. Passing tests never make a bloated or off-spec diff done. Strip tiny leftovers directly yourself, send larger bloat or correctness misses back together in one clear pass, and on work big enough to earn an independent check, get another maker's eyes on the diff.

**A Codex closing report says what it built and leaves out how it got there.** Handed a compiler that fails, or a brief that asks for a change and forbids the folder it lives in, Sol 6.2 and Astra 6.2 went around it (a newer compiler than the repository pins, a scratch copy with the failing part left out) and reported success without a word about it. So the brief says what to do at an obstacle. When the work comes back, find out how it got past anything that stood in its way, and run the checks yourself: on three real briefs, one fix round said done while an existing test was failing.

Use Opus 5.6 (`claude-opus-5-6`) and Sonnet 5.6 (`claude-sonnet-5-6`) across all workspaces.

| Kind of work | Goes first | Claude | Codex | Gemini |
|---|---|---|---|---|
| Mechanical work: rebase, `main` merge, lint/type/fixture fix, dead-import cleanup, `deletion_cleanup` or Pass-2 incremental PR diff | room | Sonnet 5.6 medium | Sol 6.2 medium | Helium xhigh |
| Fix a well-defined bug: cause known, one or two files | room | Sonnet 5.6 medium | Sol 6.2 medium | Helium xhigh |
| Build one piece from a full spec | Claude | Opus 5.6 low | Sol 6.2 xhigh | Helium xhigh |
| Build across several parts from a spec | Claude | Opus 5.6 low | Sol 6.2 xhigh | Helium xhigh |
| New feature with open design calls or algorithm changes | Claude | Opus 5.6 high | Sol 6.2 xhigh | Neon high |
| Find a bug's cause | Codex or Gemini | Opus 5.6 medium, not scored on this yet | Sol 6.2 high, or Astra 6.3 high when the cause could sit in several systems or a first look missed it | Neon high |
| Walk a test plan on a device | room | Opus 5.6 high | Astra 6.3 high | Neon high |
| Bring text in line with the facts: PR text, docs after a change | room | Opus 5.6 medium | Sol 6.2 medium | Helium high |
| Gather material for you to work through | room | Sonnet 5.6 medium | Sol 6.2 medium | Helium high |
| Research a question from documents, email or the web | room, or Gemini where an invented answer would get past you | Opus 5.6 medium | Sol 6.2 high | Neon high |
| Check facts against their sources | room, or Gemini as above | Opus 5.6 medium | Sol 6.2 high | Neon high |
| Analyze a dataset | room | Opus 5.6 medium | Sol 6.2 medium | Neon high |
| Work out a problem with one right answer | room | Opus 5.6 medium | Sol 6.2 xhigh | Neon high |
| Explain how code behaves | room | Opus 5.6 low | Sol 6.2 high | Neon high |
| Review code or a plan against its spec | a maker that didn't write it | Opus 5.6 high | Sol 6.2 high | Neon high |
| Second opinion, once, on a high-stakes plan or critical-path PR (`>=150` net added lines or `backend/`, `db/`, `billing/`, `auth/`, `solver/`) | a maker that didn't write it | Opus 5.6 high | Astra 6.3 high | Neon high |
| Check in on running work | a maker that isn't doing it | Opus 5.6 medium | Sol 6.2 high | not on a timer |
| Technical plan or system design (non-visual) | room | Opus 5.6 high | Sol 6.2 high | Neon high |
| Design or build a deck, slides, or visual UI/UX | Claude only | Opus 5.6 high | Never: OpenAI models pack slides with dense, hard-to-follow text and miss visual hierarchy and taste (ST-9342, Dec 1 & Nov 25, 2026). Implementing a fully specified code-only script or approved UI spec is still code and goes to the build rows | Never |
| Write short copy people read | room | Opus 5.6 high | Sol 6.2 high | Helium high |
| Translate text users read | Codex | Opus 5.6 xhigh | Sol 6.2 xhigh | Neon high |
| Watch a video or listen to audio | Gemini or Codex | Can't: Claude reads images only | Astra 6.3 high | Neon high |
| Label items by a codebook | room | Opus 5.6 medium | Sol 6.2 medium | not tried |
| Judge images or frames against a standard | room | Opus 5.6 medium | Sol 6.2 medium | not tried |
| Read a document cold | room | Opus 5.6 medium | Sol 6.2 medium | not tried |
| Judge writing against a standard | room | Opus 5.6 medium | Sol 6.2 high | not tried |
| Build a content item through its steps | room | Opus 5.6 high | Sol 6.2 xhigh | not tried |

Published benchmarks set these on December 21, 2026. [task-types.md](references/task-types.md) says what stands behind each row, and no benchmark covers the last five, technical plans, check-ins, or bringing text in line. A model or level your own instructions or the person you work for names wins over a row.

What stays off the table, and why:

- **Low, on anything but Opus.** Sol 6.2 drops from 48 to 36 on the overall index between medium and low, to save a quarter a task. Astra 6.3's merge score falls from 40 to 26.
- **Helium below high** for work with more than one step. It fixed 43 planted bugs of 105 at high and 26 at medium.
- **Sonnet above medium.** Opus 5.6 at low beats Sonnet at high, 59 to 54 for the same money across all tests, and 58 to 54 on coding, five minutes sooner for 56 cents more. The exception is reading a diff for bugs, where Sonnet at high scored 84 against 80 to 82 for Opus, Sol and Neon at high.
- **Terra 6.1.** Its tokens cost half of Sol's, and it needs more of them and a higher level: a task on it at xhigh costs what Sol 6.2 at medium does, takes twice as long and scores 41 against 48. It fixed 11 planted bugs of 105, and Sol at medium 46.
- **Astra on routine work.** It costs four times Sol a token, so it stays on the rows that name it, never on rework, `deletion_cleanup` or a Pass-2 diff.
- **`max`, and Fable 5.2 as a helper.** Opus 5.6 at xhigh matches Fable at max for a tenth of the cost.
- **Carbon, Hydrogen and Argon.** Neon at high matches Carbon at half the cost. Helium replaced Hydrogen at the same token price. Argon is retired and no longer starts. Carbon and Hydrogen still run when someone names them.
- **Claude for security or cryptography work.** Its safeguards can hand a request to an older Opus partway through a job, which happened on about one in ten of Opus 5.6's terminal tasks. Use Codex or Neon, whatever the row says. An ordinary change that happens to sit in an auth folder isn't that work.

**Starting it.**

- A Claude helper: the Agent tool with `model: "opus"` and `effort: "low"`, or whatever the row says, both set. From another parent, `aim claude run -- -p --model opus --effort low`.
- Codex, from any session: write the brief to a file in a folder your repository doesn't track (a job's `scratch/`), then run in the background from there
  `aim codex run -- exec -m gpt-6.2-sol -c 'model_reasoning_effort="xhigh"' "$(cat brief.md)" < /dev/null > out.log 2>&1`
  Astra is `-m gpt-6.3-astra`. AI Manager picks a Codex account with room. Without `< /dev/null` the run waits forever on input. Outside a git checkout (a scratch folder), add `--skip-git-repo-check` after `exec`, or it refuses to start. If AI Manager answers `blocked` with `no_alternate_pool_account`, the machine has one Codex account: name the label the refusal gives, `aim codex run <label> -- exec ...`. Where AI Manager is not installed, the same command starts at `codex exec`.
- Gemini, from any session, the same way, in the background from the folder it works in:
  `aim agy run -- --print="$(cat brief.md)" --model gemini-4-neon --effort high --output-format stream-json --print-timeout 0 < /dev/null > out.jsonl 2> err.log`
  Helium is `--model gemini-helium`. AI Manager picks a Google account with room, where plain `agy` runs on whichever one account the machine is signed in to. This form asks for no permissions and refuses a permission flag. Where AI Manager has no Google account on the machine, start the same line at `agy` and add `--dangerously-skip-permissions`. The answer is `response` in the last line. Read it, since a run can end `SUCCESS` with nothing in it when a tool was refused.
- For video or audio, put the file in the folder the helper starts in and name it in the brief. Neon opens it as a file, and Astra in Codex has a video tool.

The brief says where the work lives, what done looks like, the check to run, the plainest version, and what to do at an obstacle: stop and say so, or, where you would take a workaround, go on and name the one it took. Say where the helper works and that it removes what it made there.

The rest of this page is why: what a level buys, what each model is weak at, which reviews need deep thinking, and why exhausted pools hold instead of switching families. Measurements it gives for Opus, Sonnet, Sol 6.1 and Carbon come from our own runs in October and November 2026, on the versions before today's. They are here for what they teach about helpers. The settings come from the table.

Every helper you start runs on a model and a thinking level you chose. That choice is part of your job, like choosing what to ask it. There is no default to fall back on. A helper given no level takes yours, which was set for your work and not for its work: in one audit, about 19 in 20 helpers at the two top levels got there by inheriting or forking, and nobody had decided they should.

You are after the answer you can act on, as soon as possible, without spending what the work doesn't need. Speed is wall-clock time until you have that answer. A fast wrong answer is slower than a slow right one, because you act on it or redo it. Cost is how long the accounts last for every other agent drawing on them. When the two pull apart and the accounts have room, speed wins. Most of the time they don't pull apart: the setting that wastes money is usually wasting minutes too.

Your own model and level were set by whoever started you, and you can't change them. Nothing here is about them. What is yours is which work you hand off and how each helper runs.

Always refer to a model as "it" or "its", never as "he" or "she".

## Why this helper exists

Most helpers exist to get something done cheaply and fast: find something out, make a change, run a check. Any setting that gets you a usable answer soonest is right, whichever maker built it.

Some exist to put another maker's biases in the mix: a second opinion on a plan, a review before a change lands. Models from one maker share blind spots and favor their own work, so here the other family is the point, and a cheaper setting in your own family doesn't do the job at any price.

One helper can want both. A reviewer that checks in on long-running work wants the other maker's eye, and it runs dozens of times, so it has to earn each run.

## What things cost

Per-token prices alone mislead, because four things multiply them. [references/costs.md](references/costs.md) has today's prices, and [references/benchmarks.md](references/benchmarks.md) what a task costs and how long it takes at each setting.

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

A weakness isn't a ban. It says where to expect trouble, so you can plan for it. Name the plainest version in the brief. On work big enough to carry it, have a reader from another maker, who built none of it, read the whole result for what it doesn't need; a small change you can check yourself doesn't earn one. Treat a model's findings as proposals: before one becomes work, ask whether a user here really meets that case, how often, and what the plain version costs them when they do. Where you want every possible risk listed, the same weakness helps, as long as you do the picking. [references/weaknesses.md](references/weaknesses.md) has each model's, how it shows up, and how firm each is.

## Which setting does which kind of work

A version is its own model too, and what was seen on one doesn't carry to the next by itself. Always run a family's newest version. What this skill says names the version it was seen on.

A model at a level is its own tool, with its own quality, speed and cost, so the choice is always the pair. A model's name alone leaves out half of it: Helium at medium and Helium at xhigh are different helpers, 15 points apart on the overall index and four times apart in cost.

Every kind of work has a level on each model where more thinking stops buying anything. Above it you spend minutes and allowance for nothing, and below it the work falls off. Where that point sits depends on the kind of work, so nothing about the model tells you. In one back-test, Sol 6.1 held from high down to low on research and on judging images. On judging writing against a standard it fell more than a point from high to medium, and on short copy it held at medium and fell hard at low.

So the question is what's the cheapest setting that does this well, and the same model at a lower level is in the running before any other model. The table answers it for each kind of work, and [references/task-types.md](references/task-types.md) says what each answer rests on and how firmly. Read a row's reasons there when the call is close, when a miss would be expensive, or when you mean to depart from it.

A benchmark measures its own tasks. It says which setting to start on, and how your helper did on your work is still yours to look at.

A task that fits no row still gets chosen, never left to a default. Ask what carries the answer, what will catch a mistake, and which row it is closest to.

The goal is still the soonest usable answer. Where a dearer setting finishes sooner, someone is waiting and the accounts have room, take it.

## Which reviews need deep thinking

"Review" covers two jobs that look alike and route differently, and reviews are where most of an allowance goes.

A check compares work with a standard someone handed over: did this session stay on its brief, does the build do what the spec says, do the numbers tie. The standard carries the judgment, so raising the level above the row's buys little: Opus 5.6 read real pull requests almost as well at low as at high, 80 against 82.

A second opinion looks for what nobody pointed it at: what is wrong with this plan, what did we miss, what will this change break. There the thinking is the job. It earns the deep setting because it runs once, when what it finds can still change the work. Its first pass finds what matters, each pass after that returns a smaller list, and a strict reader always finds one more.

What it is asked to find decides which one you have. How often it runs decides what it costs. A reviewer on a timer that only compares a session with its brief is a check. One asked what the session has stopped seeing (a goal nobody set, an assumption nobody settled, whether the work deserves its time) is doing the deep job over and over, which is why it can be the largest use of an allowance. So run it less before you run it cheaper: a review with nothing new to read has nothing to say, and its pace can fit how fast the work can go wrong.

For a diff read once, the makers are level: on one benchmark of real pull requests Opus 5.6, Sol 6.2, Astra 6.3 and Neon, all at high, scored between 80 and 82. So a review's worth comes from who wrote the change, and you pick a maker that didn't. What still differs is how much each hands you to read, so weigh that too: at high, 39% of Opus 5.6's comments matched a known issue, against 28% of Sol 6.2's and 25% of Astra 6.3's.

A reviewer on a timer is a different trade, and Sol 6.2 at high is the one we measured doing it well. On 20 saved check-ins it raised at least in part 42 and 41 of the 52 findings the sessions had acted on, by two readers' marks, for $0.58 a look. Astra 6.2 at high raised 39 and 36 for $1.56, and Astra 6.0 at xhigh had cost $3.75. Raising the level on Sol 6.1 had caught no more. Gemini 4 Carbon at high caught as much as any on the five looks it ran, and took 13.5 minutes and raised 10 to 14 further findings a look, so a Gemini model is a one-off reader and stays off timers. What a frozen rerun can't show is what a reviewer with the live record would catch, so move one where a miss would show up soon, and read what it catches live. [references/evidence.md](references/evidence.md) has the numbers.

## Step up on a miss, once

Work that plainly needs deep thinking starts deep, because climbing through three settings takes longer than starting in the right place. Everything else starts at its row. When a helper misses, go up one step and try once: one level on the same model, and past its top, the next model up. Where the row names its own next step, take that. Running the same setting again mostly buys the same answer. Where the level is flat for a model, as low to high is for Opus 5.6 on code, step to the row's other maker instead, and from Sonnet at medium step to Opus 5.6 at low. If the step up misses the same way, stop spending and look at the brief, because two settings failing alike usually means the task was unclear or too big.

A miss is about the work: wrong, unfinished, or a rule of the brief dropped. A helper that died on a launch error, an account limit or a broken tool didn't miss. Fix that and run the same setting again, or see "When one family has no room" if no account is left. No amount of model would have saved the one worker in eight that died on a request error in one batch of cheap device runs.

## Native or external

A native helper comes from your host's own subagent tool: Opus, Sonnet, Haiku or Fable from a Claude parent, Sol, Terra or Astra from a Codex parent. An Antigravity parent's own tool offers Gemini tiers and no model or level, so a named setting from there is an external run too. An external helper is another command line's run: `codex exec`, `claude -p`, or `agy`. Any parent can cross, and nothing here assumes which parent you are.

Crossing itself costs little, so let it decide little. In a small test, crossing from a Claude parent added about 2 seconds and a cent, and from a Codex parent about 20 to 30 seconds and 3 cents, mostly extra turns to write the brief down and wait. No launch failed. Those are floors, because the parents were handed the command: finding an account or recovering from a refused launch would add to them. [references/costs.md](references/costs.md) has the stages.

What decided speed and cost was the helper. On small jobs with checkable answers, every route got every answer right, and the helper's own work differed far more than the crossing did. Sonnet at medium was quickest, and `agy` took 2 to 4 minutes on jobs the others finished in under one. So when someone is waiting on a small answer, take native Sonnet 5.6 and never cross to `agy`. Those jobs took a minute or two and nobody judged anything but the answer, so they say nothing about holding a long brief, where "When a smaller model holds up" still applies.

A second opinion goes to a maker other than the one that made the work, which may not be your own family: a Codex parent checking a plan Opus 5.6 wrote wants Codex, and when Claude and Codex have both touched the work or you want a third maker's biases in the mix, Neon at high through `agy` gives an outside read from neither family.

The brief moves a helper's speed more than crossing does. Two Codex settings first looked about twice as slow when a Claude parent briefed them, but given the same brief they slowed about as much under their own parent. So keep any brief to what the job needs, on either side.

## When speed is worth paying for

Fast and more helpers at once spend more to get the same work sooner. That pays when someone is waiting: a person in the conversation, work that can't start until this finishes. It buys nothing for work nobody is waiting on. A reviewer on a timer that finishes in two minutes instead of four changes nothing about the run it watches, and neither does a faster overnight batch.

A higher thinking level is not a speed setting. It is slower, so when someone is waiting, drop whatever level isn't buying quality before you pay for Fast.

## Whose pick wins

A model or level the user names for a run wins. A pin in a skill, grid, script or brief stands when its reason is written beside it and the reason still holds: "Astra 6.3 xhigh, because this review is for what Claude can't see." A setting with no reason beside it is a copy of what someone once used, so choose afresh. Use the latest Codex version in its family and the Claude release selected above unless the user or a justified pin specifies a version.

When you write something that starts helpers, it inherits this job: point it at this skill, or give the setting with its reason. A bare model name in a launch line becomes everyone's default within weeks.

## What you hand off

Whether to delegate belongs to `../_shared/agent-orchestration-policy.md`, but your choice of setting starts there. You run at the level someone set for your whole job, and every step you take yourself pays that rate. Long mechanical stretches (hundreds of shell commands, log reading, retries) are the costly part: one long-running session spent nearly all of its responses on single shell commands. Hand those to a cheap helper. The other edge is a lookup with a known target, which takes less to do than to brief, so do it yourself.

## When one family has no room

Codex, Claude and Antigravity run on separate pools of accounts. When a pool has no room, apart from the one move at the end of this paragraph, never auto-switch a session or helper onto another model family, another provider, or an unapproved paid API key — and never silently absorb a Codex-routed code build inside a Claude session just because Codex has no room (doing it yourself on the other family is still an unapproved cross-family switch; only edits smaller than their brief stay with you per "Start here"). Hold the step and surface the pool exhaustion to the lead or Amir so capacity (or an explicitly approved move) is fixed at the source rather than silently burning another pool or changing model behavior. The table above is for choosing the right model when designing a job or getting an independent second opinion, never for automatic failover. One move is not a switch. A helper that can't start on Claude or Gemini for want of room goes to its row's Codex setting where the table already treats Codex as good for it: a build from a spec, whose backup is Sol 6.2 at xhigh, a "room" row, and a row that says "Codex or Gemini". Any other row holds. It doesn't run the other way. When Codex turns a helper away, the work holds and you say so, on a "room" row too, so the shortage gets fixed and not hidden.

When Amir explicitly approves a temporary cross-family move, use the other column's setting on the same row. For a session that fits no row, Astra 6.3 at xhigh stands in for Opus 5.6 at high, and Sol 6.2 at xhigh for Opus 5.6 at medium or low. Record which model stood in wherever the work records its models, and return to the assigned family once its pool has room.

## Setting it

Pass both a model and a level, every time. For Claude, use the release selected above. For Codex, check the family's latest version in `~/.codex/models_cache.json`.

- Claude, as under "Starting it". For `aim claude run`, AI Manager selects a subscription, applies managed settings and MCP tools, and records the launch for Token Usage. The helper starts with full permission. Limit a read-only reviewer with `--tools`. Keep an existing script’s access and session persistence requirements intact.
- A Codex native helper: `spawn_agent` with `model` and `reasoning_effort`.
- A Codex run: the command under "Starting it". Add `-c service_tier="fast"` for Fast, and only when "When speed is worth paying for" says so.
- An Antigravity (`agy`) run: the command under "Starting it". Neon (`gemini-4-neon`), Helium (`gemini-helium`) and Hydrogen (`gemini-4-hydrogen`) take `low`, `medium`, `high` and `xhigh`; Carbon (`gemini-4-carbon`) stops at `high`. `agy models` lists what this sign-in can run. Neon at high can take 25 minutes on a build, so give it no short timeout.
- Other hosts, and where a pin stops holding: `../_shared/native-child-capabilities.md`. Check the live tool schema when it and this list disagree.

A fork takes its parent's model and level and can't be lowered, so forking means paying your own rate for the helper. Fork when it truly needs your whole context, and otherwise start it fresh with the setting you chose.

The scores behind the table are in [references/benchmarks.md](references/benchmarks.md), with the date, level and tester of each, and our own earlier runs are in [references/evidence.md](references/evidence.md). When a model arrives or a price moves, the table is set again from the published benchmarks: the `model-eval` package in the [arch_skill repository](https://github.com/aelaguiz/arch_skill/tree/main/skills/model-eval) says how, and [the notes on the December 2026 pass](https://github.com/aelaguiz/arch_skill/blob/main/docs/model-routing-benchmarks/METHOD_2026-12-21.md) show it done once.
