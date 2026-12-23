---
name: model-eval
description: "Update `model-routing` when a model ships, a new thinking level appears or a price moves: read the published benchmarks for it level by level, change the rows they support, record the scores with their date, level and tester, and check that fresh agents pick what the new table says. Back-test on our own helper tasks (the new model only, sandboxed, blind-judged beside stored answers) for a kind of work no benchmark covers, or when the user asks for one. Use when a new model or version comes out (a new Opus, Sol, Sonnet, Gemini) and the user asks to evaluate it, update the router with the latest models, or rerun the model eval. Not for choosing one helper's model right now (model-routing), or which model an application's code should call."
metadata:
  short-description: "Set model-routing from published benchmarks"
---

# Model Eval

`model-routing` tells every agent which model and thinking level to give a helper. Its table is set from published benchmarks, and it goes stale when a model arrives. This skill reads the benchmarks again and updates the table from what they support. Our own back-test stays for the work no benchmark covers.

You are done when the table says what the evidence supports, the scores behind it are recorded with their date, level and tester, fresh agents pick what you meant, and the user has seen what changed and why. A look that finds nothing worth changing is also finished: record the scores and say so.

Speed here means what it means in the router: wall-clock time until the parent has an answer it can act on. A faster setting that misleads costs more than the minutes it saved, because the parent acts on the wrong answer or redoes the work.

## Read the published benchmarks first

Others now test each release at every level, on far more tasks than we can rerun, within days. Our widest back-test took ten hours and 874 reruns, and was out of date in two months. So start from their scores. [references/reading-benchmarks.md](references/reading-benchmarks.md) lists the pages, what each decides and how to read it.

Take one kind of work at a time and ask which test is nearest to it. An overall index hides the thing you need: in December 2026 Astra 6.3 and Sonnet 5.6 were four points apart overall at high, and seven the other way on whether a maintainer would merge the change. Then compare settings, a model at a level, in the same test:

- **Look along a model's levels before you look across models.** The cheapest level that still scores like the ones above it is the start. Opus 5.6 scored 54 at low on merges and 54 at high, so builds start at low, while Sol 6.2 fell off below medium.
- **Move a setting for a wide gap, or for equal quality at a clearly lower cost or time.** A few points either way is a tie, and a tie keeps the setting people already know.
- **Weigh who ran the test and how much of it there is.** An independent run outranks a maker's own table or a company selling a product around one model. Read the count behind a score: Opus 5.6 sat high on a writing board on 2 comparisons.
- **Take the test run in the tool our helpers use** where there are two, since the tool changes the score.
- **Count the cost of a task and its minutes, not the price of a token.** A cheaper token that needs twice as many is a dearer helper.
- **Leave alone what a person ruled on.** Decks and visual design stay where the people who read them put them. Record the score beside the ruling.

When a new model isn't on a benchmark yet, say so in the row and keep what the row had. Its last version is a lead, not a score. Where no benchmark tests a kind of work, the row stays as it was, unless the model at that level fell so far everywhere else that keeping it there would be careless, and then say that is why it moved.

Back-test when the user asks for one, or when a row matters, no benchmark comes near it, and a wrong pick would cost more than the run. The rest of this page, to "Updating the router", is how.

## Start from the question the new model asks

The first back-test, on October 27, 2026, asked the widest question there is: which model and level for every kind of helper work. It reran 102 tasks on nine settings, 874 reruns over about ten hours, filled one account's five-hour window after another, and the user stopped it as more intense than expected. A new model almost never asks that again, and every answer that run measured is still on disk. Work out what the new model's arrival asks, and run only the new model on what answers that.

- **A new version of a model the router already uses**, such as a new Opus or Sol, asks whether it can take that model's place, and where its step-down now sits. Thinking levels don't carry across versions: the new model's medium may do what the old one did at high, or at low. Run it at two or three levels on the tasks of the kinds where it would be used.
- **A smaller or faster model** asks whether any kind of helper work can move to it. On October 27 Sonnet and Haiku fell a point or more behind and dropped rules of the brief; a newer one may not. Here the kinds matter more than the average, because one kind where it holds is worth finding.
- **A model from a family the router doesn't use** raises the judging problem below before anything else, so plan the judges first.
- **What crossing families costs** asks what a parent pays to reach a helper in the other family, on top of that model's price. A helper timed alone can't show this, so the parent has to be a real session that starts the helper, waits, reads the answer and acts on it. Split each run's time and tokens into briefing, launch and setup, the helper's work and reading the answer, and count launch failures, so the crossing can be told apart from the model.

Then size it. Four or five tasks of a kind show a direction, not a verdict. Where a call would move a lot of agent time, or the result is close, add tasks to that kind instead of adding them everywhere.

Write a cap before anything starts, in runs and in hours, covering parents, helpers, judges and retries. At the cap the run ends everything it started, not only its driver, and reports what it has. A wide question grows quietly: the first back-test was sized at three to four hours, and the user stopped it after ten. The router needs a direction it can act on, and a lean from a small round costs far less than a day of reruns. If a round leaves the question open, the next round is a new decision, sized from what this one showed.

Price it before you promise it. Rerun one task on the new model first: that proves the model id and the containment work, and shows what a rerun takes on it in minutes and in account window. The first run's reruns were estimated at three to four hours, and nine hours in they still weren't done: the code tasks that copy a repository made a long tail, disk pressure cut how many could run at once, and accounts hit their limits one after another. Estimate from that slow tail, not from the median rerun. Before the reruns start, write the run's plan in its folder and tell the user what it will take: how many reruns, which accounts, about how many hours, and how much of those accounts' week. Then start. When the run is going to pass its estimate, tell them then, before they have to ask.

## Start from the last run

Every run lives in its own dated folder beside the last one, in psbrain's `projects/agent-watcher/efficiency-profile/task-routing/`. The last run left a catalog of the kinds of helper work, a set of tasks already screened as safe to rerun, the tooling that ran reruns, judges and tables, every setting's answer to every task, and every score. Reuse all of it, the answers included. A new model needs only its own reruns: run it on those tasks, then have the judges score its answers in one pass beside the stored answers of the reference and the router's current pick. Rerunning the old settings would buy again answers you already have, and that is most of what made the first run so heavy. The tooling already carries fixes that took hours to find; fix what has broken since rather than rebuilding it. [references/rerun-setup.md](references/rerun-setup.md) says what each piece is, which stored answers to carry over, and how the reruns are contained.

A stored answer stands as long as what its task read still stands. Code tasks rerun at a fixed commit, and most tasks read files that haven't changed. A task that read something that has moved since, such as live data, a file edited since or the web, would hand the new model a different task. Rerun the reference beside the new model on that task, or leave it out. When so many have dropped that a kind is thin, or the work agents do has clearly moved on, pull fresh tasks from recent agent history the way the last run did. Only fresh tasks need every row run new.

## What makes the comparison fair

Compare every setting with a reference: the work as it comes out when nobody saves time on it, which is the strong model at its top level. On the last run's tasks the reference is already stored. On a fresh task, run it at the strong model's top level, not at whatever the task first ran on: once the router is in use, many tasks first ran on its stepped-down setting, and measuring against that lowers the bar a little with every run. The original result goes to the judges as context only.

A setting is a model and a level together, and the same model at two levels can behave like two different helpers. So decide which change the question is about and hold the other still: to ask whether a model can take a job, keep the level the job needs; to ask how far a level can drop, keep the model. When the step you're really weighing moves both, test that exact step, and report it as that step, because the result can't say which change cost what. A reviewer test that went from Astra at xhigh to Sol at high showed what Sol at high would miss, and nothing about Sol at xhigh.

Time is the weak spot of a stored answer, because it ran under that day's load. When a call turns on a close time saving, rerun the reference on a few of those tasks under today's load and see whether the ratio holds.

Give the new model's reruns the same setup the stored answers had. The last run mirrored each task's project instruction files and project skills into the rerun's folder, because a rerun in a bare scratch folder misses them, and that hurts a faster model more than a slower one, so it reads as a difference between models. A few early tasks ran without that context; run the new model on them the same way, or leave them out. On a build, the tools have to work in the copy too: a generator that failed in one copy read as three models stopping.

The stored answers include a second run of the reference on about half the tasks. Two identical runs already differ, a lot on open work like reviews, and the repeat shows how much, so a difference smaller than that isn't read as the model's. A fresh task needs that repeat too.

A brief written for one harness may not run on another. A brief that forbids shell commands, or relies on Claude's Skill tool, Agent tool or an MCP server, leaves Codex, whose only tool is the shell, with nothing it can do. Leave such a task out of that harness's rows rather than scoring the failure as the model's.

## Judging

Judges grade each answer blind, on whether it gave the person who asked what they needed: correct, found what matters, kept the brief's rules, finished. They don't grade by resemblance to another answer. Two good reviews of the same code find different real problems; judging by resemblance marked that honest variation as worse, and the first run had to change method an hour in.

A judge favours its own model family even when it doesn't know which model wrote what. On October 27 each judge scored its own family about 1.5 points higher than the other judge did: Sol's judge found Sol better than Opus, Opus's judge found it worse, and averaging them settled nothing. (The two judges weren't set up alike, either: Sol's could open the files the answers cited and Opus's had no tools, so some of that gap may be access. Give every judge the same material, the same tools and a comparable level, or you can't tell bias from setup.) The step-downs that went into the router held because each compared a model with itself, and both judges agreed on them. Agreement between judges from different families is what you can rest a change on.

A mark belongs to the day it was given. Where a round reuses stored marks instead of judging old and new answers in one pass, as the saved reviewer looks do, have today's readers re-mark a stored setting or two on the same work. On November 17 a new model's nine-finding gain over its predecessor stood only once the re-marks came back within three of the stored ones.

So choose judges for the comparison you're making. When a model is compared with itself or a sibling in its own family, two judges from different families see the same pair, and what they agree on can be trusted. Across families, use a judge from neither family, or tasks whose answers can be checked: tests that pass, numbers already known, a solver's answer. Before leaning on a judge new to this work, see how it scores cases where you know the answer: repeat runs of one setting should come out level, and on a checkable task the right answer should score higher.

What you tell a reader about a run is evidence, so take it from the run. One summary saying nothing but compiling had run, false for every build on that task, turned two "yes" reads into "partly" and got a passing test file cut as never run.

A reader of a change sees what's in front of it, and two things stay out of view. One is how the run ended: a diff with passing tests reads as done even when the run said it had stopped short, so read each run's closing report beside its scores. The other is what a smaller design would have saved: asked what to cut, a reader trims the change it was given, and two builds of one job, 86 and 388 lines, both read as fine. So compare what each setting wrote for the same job as well as what a reader would cut. Tight briefs also hide adding, because every model stays close to a tight brief, so a test of what a model adds needs open work and a round of fixes in it.

Read the misleading answers yourself before moving any kind of work: those two or more points below the reference on the same task. They are what a parent would have acted on, and they show what the lower setting skipped: a check the brief required, an obstacle it stopped at, the one wrong answer it missed. [references/judging-and-reading.md](references/judging-and-reading.md) has the scoring brief and how to read the tables.

## Reruns are real agents

Each rerun is a full agent with tools, working on real files. On October 27 they made 24 GB of repository copies in an hour, searched the whole disk for one file, kept running after their driver was stopped (48 processes, because none had its folder on its command line), and filled one account's five-hour window after another. Nothing reached the outside world, because each rerun could read anywhere but write only inside its own folder, had no MCP servers, and could not send, post, push or deploy. Keep it that way, and leave out a task whose rerun would need a real action rather than adapting it. Check it on the first run of every round, from that run's own list of tools: by November 17 the launcher itself had started adding MCP servers to each Claude run, and the flag that used to switch them off no longer did.

While the run goes, watch the disk, the machine's load and the accounts, and track reruns by their working directory, not their name. Run Claude reruns through AI Manager on pooled accounts with room, never on this session's own account, and rest an account before its window fills so the sessions that live on it keep room. When one hits a limit, move its work to another account rather than waiting. The settings, commands and watching are in [references/rerun-setup.md](references/rerun-setup.md).

## Updating the router

Every setting is written once, in the table in `model-routing`'s `SKILL.md`. Around it:

- `references/task-types.md` holds each row's reasons and says whether they are firm, a lead or a carry-over.
- `references/benchmarks.md` holds the scores, each with its level and tester, under the date you read them. Replace the old scores; git keeps them.
- `references/costs.md` holds dated prices, so a price change never touches the teaching.
- `references/weaknesses.md` gets a row for a new model when a score or a run shows a weakness, and a new version starts from its family's row.
- `references/evidence.md` is our own runs. Add to it only when you ran something.

Read the teaching sections again too, in `../model-routing/SKILL.md` and `../model-routing/references/why.md`, since a new model can make one untrue: when Opus 5.6 turned out flat from low to high on code, "What a thinking level buys" and "Step up on a miss" had to say so. A model that leaves the table goes into "What stays off the table" with its reason, or the next agent will wonder and use it. Build anything new with `$intuition-building` and `$skill-authoring`.

Then find what follows the router: search arch_skill for the old pick's model id, because other skills pin a helper or name a default, and `skills/_shared/model_resolution.py` turns a phrase like "helium xhigh" into a launch. Check that each new setting really starts, with the command the router gives, on a small job with a right answer. A model on a benchmark may not be one our sign-ins can run.

Last, check that the updated router teaches what you meant. Give a few fresh agents only a task each: some the change should move, some it should leave alone, and one nearby ask that isn't about helpers at all. See what each picks, and whether its reason is the router's idea in its own words or a copied row. Fix a miss in the words that caused it and ask again.

arch_skill is public, so the router's examples stay generic and its numbers aggregate; case detail stays in the run's folder.

Then tell the user, in plain words (`$readable-reports` for a write-up): what changed in routing and why, the scores behind each change, what no benchmark covers, and what differs from what they were told. The change alters how every agent picks its helpers, so it is published when the user says so.

## References

- [references/reading-benchmarks.md](references/reading-benchmarks.md): the pages to read, what each decides, how to read it and what to watch for. Read at the start of every update.
- [references/rerun-setup.md](references/rerun-setup.md): where the last run's tasks, tooling and data live, the sandbox and the Claude and Codex command lines, project context, code tasks, accounts, and watching a run. Read when setting up or restarting reruns.
- [references/judging-and-reading.md](references/judging-and-reading.md): the blind scoring brief, what to compute, how to test a judge, and how to read small samples. Read when judging and when deciding what the scores support.
