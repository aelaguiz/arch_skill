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

- **Yes, and it is code**: it goes to a helper, whichever model you are. A build someone will merge (one piece or several parts from a spec) starts on Opus 5.6 at low, or at high when most of what the brief asks for would pass its tests while broken (wording, naming, what not to touch). Asked whether a maintainer would merge the change, the benchmark gives it 54, within a point of every level above, and gives Sol 6.2 at xhigh, its backup, 40. Mechanical work that ends in a check (a rebase, a rerun, a sweep, a well-defined fix) goes to Sonnet 5.6 or Sol 6.2, both at medium. This holds when you were about to write the code yourself: write the brief instead. When you lead work in Pod Base, whether to hand it over at all is `pd skill temporary-choosing`; this table starts once you have decided to. How to start it is under the table.
- **Yes, and it is not code** (gather, recount, check against sources, label, research from documents): the row below, at the level it names, a test plan walked on a device included. A look you need back inside a minute takes Sonnet 5.6 at medium, whatever the pools show.
- **No.** Its value is what it notices that nobody pointed at, the spec still has open calls, a passing check would not show it is right, or a miss reaches money, players or a number someone acts on. Keep it strong: do it yourself, or give it to whoever its row puts first, at high or above (Opus where the row says Sonnet, except where the row says Amir chose Sonnet). A second opinion on your own work goes to another maker.
- **It is smaller than its brief** (a line or two in code you already hold, a lookup with a known target): do it yourself.

**Which column.** Where a row's "Goes first" names a maker, start there. Where it says "room", Claude's and Codex's settings do that work about as well as each other, so what decides is whose accounts can spare it, and that moves by the hour: `pd pace` prints "Most room first", and you take whichever of those two comes earlier there, or Codex when you can't get that line. **Until January 1, 2027 at 6 pm Central, a "room" row starts on Codex.** Amir chose on December 28, 2026 to go on using it freely, so don't save it, even when "Most room first" puts it last. It was refilled early on three evenings in a row, but nobody knows whether that will happen again, so don't plan on a refill tonight. If Codex has nothing left, that's expected: run the row's Claude setting until it refills. Where a row says "Codex or Gemini", either will do, and Codex is the quicker when someone is waiting. Otherwise use Gemini when you want an outside read from neither of the other two makers. On a "room" row its column says what to run when someone has asked for Gemini. Its accounts often look the emptiest, and that is no reason to go there: a Gemini run often takes about twice as long, and its launches have failed more often. A pool with no room left is under "When one family has no room".

**What a helper builds is a proposal, and you read it before it counts.** OpenAI's models guard against every failure they can imagine, each guard looking responsible alone, and Opus writes more code than the others for the same job. So the brief names the plainest version that does the job and says to add nothing past it. When the work comes back, read the whole diff (not just the test result) for unneeded machinery (a check, retry, fallback, option, flag or abstraction for a case no user here meets) alongside correctness, and against the brief, since a low level is where a rule of a long brief gets dropped. Passing tests never make a bloated or off-spec diff done. Strip tiny leftovers directly yourself, send larger bloat or correctness misses back together in one clear pass, and on work big enough to earn an independent check, get another maker's eyes on the diff.

**What Codex works on.** Amir set this on December 27, 2026. Codex fixes bugs, brings code that does the same job in several places down to one shared path, and repairs numbers, working each one out a second way so we can be sure it's right. Other engineering of that kind is Codex's too. It never writes copy, and it never touches the content of our lessons, puzzles, website or app listings. A bug on a screen, a page or in a listing tool is still Codex's to fix, with the words left as they are. When the fix needs new words, Claude writes them, and on an app's screens that's Sonnet 5.6. Say this in every Codex brief that goes near those places, because a Codex session told to fix a screen will reword it.

**A Codex closing report says what it built and leaves out how it got there.** Handed a compiler that fails, or a brief that asks for a change and forbids the folder it lives in, Sol 6.2 and Astra 6.2 went around it (a newer compiler than the repository pins, a scratch copy with the failing part left out) and reported success without a word about it. So the brief says what to do at an obstacle, and what isn't one: a wrong path, a tool it hasn't found or a slip in its own command is the builder's to fix and carry on. When the work comes back, find out how it got past anything that stood in its way, and run the checks yourself: on three real briefs, one fix round said done while an existing test was failing.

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
| Write the words on our apps' screens | Claude | Sonnet 5.6 medium: Amir made it our in-app copywriter on December 28, 2026. An Opus session hands these to it too | Never, as below. For Poker Skill and our games, [the copy standard](https://pods.fun.country/#/thing/PG-7762) has the brief and the command | Never |
| Write other copy people read: marketing, emails, pushes | Claude | Opus 5.6 high | Never: its copy is bad (Amir, December 27, 2026). It may fix a plain typo it finds in other work | Helium high |
| Translate text users read | Claude | Opus 5.6 xhigh. In our new apps (every game and app but Poker Skill), Sonnet 5.6 xhigh: Amir, December 28, 2026 | Never, as for copy | Neon high |
| Watch a video or listen to audio | Gemini or Codex | Can't: Claude reads images only | Astra 6.3 high | Neon high |
| Label items by a codebook | room | Opus 5.6 medium | Sol 6.2 medium | not tried |
| Judge images or frames against a standard | room | Opus 5.6 medium | Sol 6.2 medium | not tried |
| Read a document cold | room | Opus 5.6 medium | Sol 6.2 medium | not tried |
| Judge writing against a standard | room | Opus 5.6 medium | Sol 6.2 high | not tried |
| Build a content item through its steps | Claude for our lessons, puzzles, website and app listings. Room for anything else | Opus 5.6 high | Never for those four (Amir, December 27, 2026). Sol 6.2 xhigh for anything else | not tried |

Published benchmarks set these on December 21, 2026. [task-types.md](references/task-types.md) says what stands behind each row, and no benchmark covers the last five, technical plans, check-ins, or bringing text in line. A model or level your own instructions or the person you work for names wins over a row.

What stays off the table, and why:

- **Low, on anything but Opus.** Sol 6.2 drops from 48 to 36 on the overall index between medium and low, to save a quarter a task. Astra 6.3's merge score falls from 40 to 26.
- **Helium below high** for work with more than one step. It fixed 43 planted bugs of 105 at high and 26 at medium.
- **Sonnet above medium.** Opus 5.6 at low beats Sonnet at high, 59 to 54 for the same money across all tests, and 58 to 54 on coding, five minutes sooner for 56 cents more. The exceptions are translating our new apps, where Amir chose Sonnet at xhigh, and reading a diff for bugs, where Sonnet at high scored 84 against 80 to 82 for Opus, Sol and Neon at high.
- **Terra 6.1.** Its tokens cost half of Sol's, and it needs more of them and a higher level: a task on it at xhigh costs what Sol 6.2 at medium does, takes twice as long and scores 41 against 48. It fixed 11 planted bugs of 105, and Sol at medium 46.
- **Astra on routine work.** It costs four times Sol a token, so it stays on the rows that name it, never on rework, `deletion_cleanup` or a Pass-2 diff.
- **`max`, and Fable 5.2 as a helper.** Opus 5.6 at xhigh matches Fable at max for a tenth of the cost.
- **Carbon, Hydrogen and Argon.** Neon at high matches Carbon at half the cost. Helium replaced Hydrogen at the same token price. Argon is retired and no longer starts. Carbon and Hydrogen still run when someone names them.
- **Claude for security or cryptography work.** Its safeguards can hand a request to an older Opus partway through a job, which happened on about one in ten of Opus 5.6's terminal tasks. Use Codex or Neon, whatever the row says. An ordinary change that happens to sit in an auth folder isn't that work.

**Starting it.**

- A Claude helper: the Agent tool with `model: "opus"` and `effort: "low"`, or whatever the row says, both set. From another parent, `aim claude run -- -p --model opus --effort low`.
- Codex, from any session: write the brief to a file in a folder your repository doesn't track (a job's `scratch/`), then run in the background from there
  `aim codex run --no-mcp -- exec -m gpt-6.2-sol -c 'model_reasoning_effort="xhigh"' "$(cat brief.md)" < /dev/null > out.log 2>&1`
  Astra is `-m gpt-6.3-astra`. AI Manager picks a Codex account with room. `--no-mcp` leaves out our connected tools (databases, dashboards, phones, the shared browser), about a dozen programs that otherwise wait for the whole run. The shell, web search and our instructions stay. Leave the flag off when the brief needs one of those tools. Without `< /dev/null` the run waits forever on input. `out.log` repeats the brief and everything the helper printed, so a search of it for a heading the brief asked for can return the brief itself. Put `-o answer.md` after `exec` and the helper's final message is saved there alone. Outside a git checkout (a scratch folder), add `--skip-git-repo-check` after `exec`, or it refuses to start. If AI Manager answers `blocked` with `no_alternate_pool_account`, the machine has one Codex account: name the label the refusal gives, `aim codex run <label> --no-mcp -- exec ...`. Where AI Manager is not installed, the same command starts at `codex exec`.
- Pictures for a Codex helper: use the `--no-mcp` line above, with `-i /full/path/one.png -i /full/path/two.png --` just before the brief. Without that `--`, the brief is read as one more picture. Never give pictures to `aim codex run --model-only`. It shuts the helper out of our files, so every picture is refused, and the helper answers without having seen any. On December 27, 2026, all 15 model-only runs that were given pictures saw none of them, and all 58 ordinary ones saw theirs.
- Gemini, from any session, the same way, in the background from the folder it works in:
  `aim agy run -- --print="$(cat brief.md)" --model gemini-4-neon --effort high --output-format stream-json --print-timeout 0 < /dev/null > out.jsonl 2> err.log`
  Helium is `--model gemini-helium`. AI Manager picks a Google account with room, where plain `agy` runs on whichever one account the machine is signed in to. Its pick can be a paid Gemini key, which bills by use. When your work must stay off those keys, name a subscription that `aim agy status` shows with room: `aim agy run <label> --subscription-only -- ...` refuses a key. This form asks for no permissions and refuses a permission flag. Where AI Manager has no Google account on the machine, start the same line at `agy` and add `--dangerously-skip-permissions`. The answer is `response` in the last line. Read it, since a run can end `SUCCESS` with nothing in it when a tool was refused.
- For video or audio, put the file in the folder the helper starts in and name it in the brief. Neon opens it as a file, and Astra in Codex has a video tool.

The brief says where the work lives, what done looks like, the check to run, the plainest version, and what to do at an obstacle: stop and say so, or, where you would take a workaround, go on and name the one it took. Say where the helper works and that it removes what it made there. When it changes something people use, open `$how-much-to-test` before you write the brief: a builder keeps every test you name and seldom thinks of the test plan by itself.

The table and what's around it are enough for most helpers. Open [why the table says what it says](references/why.md) before you depart from a row, when no row fits, when a run will repeat (a reviewer on a timer, a loop, a fan-out), or when you're choosing a second opinion. It covers what a level buys and costs, when a smaller model holds up, what each model is weak at, which reviews need deep thinking, and crossing to another maker. Measurements this skill gives for Opus, Sonnet, Sol 6.1 and Carbon come from our own runs in October and November 2026, on the versions before today's. They are here for what they teach about helpers. The settings come from the table.

Every helper you start runs on a model and a thinking level you chose. That choice is part of your job, like choosing what to ask it. There is no default to fall back on. A helper given no level takes yours, which was set for your work and not for its work: in one audit, about 19 in 20 helpers at the two top levels got there by inheriting or forking, and nobody had decided they should.

You are after the answer you can act on, as soon as possible, without spending what the work doesn't need. Speed is wall-clock time until you have that answer. A fast wrong answer is slower than a slow right one, because you act on it or redo it. Cost is how long the accounts last for every other agent drawing on them. There is plenty of usage and Amir manages the limits, so never slow or hold back work to save it: when the two pull apart, speed wins. Most of the time they don't pull apart: the setting that wastes money is usually wasting minutes too.

Your own model and level were set by whoever started you, and you can't change them. Nothing here is about them. What is yours is which work you hand off and how each helper runs. This guide is for helpers. To choose a team for a job in Pod Base, and the model each of its agents runs on, see "Which team?" in `pd skill temporary-choosing`.

Always refer to a model as "it" or "its", never as "he" or "she".

## Step up on a miss, once

Work that plainly needs deep thinking starts deep, because climbing through three settings takes longer than starting in the right place. Everything else starts at its row. When a helper misses, go up one step and try once: one level on the same model, and past its top, the next model up. Where the row names its own next step, take that. Running the same setting again mostly buys the same answer. Where the level is flat for a model, as low to high is for Opus 5.6 on code, step to the row's other maker instead, and from Sonnet at medium step to Opus 5.6 at low. If the step up misses the same way, stop spending and look at the brief, because two settings failing alike usually means the task was unclear or too big.

A miss is about the work: wrong, unfinished, or a rule of the brief dropped. A helper that died on a launch error, an account limit or a broken tool didn't miss. Fix that and run the same setting again, or see "When one family has no room" if no account is left. No amount of model would have saved the one worker in eight that died on a request error in one batch of cheap device runs.

## Whose pick wins

A model or level the user names for a run wins. A pin in a skill, grid, script or brief stands when its reason is written beside it and the reason still holds: "Astra 6.3 xhigh, because this review is for what Claude can't see." A setting with no reason beside it is a copy of what someone once used, so choose afresh. Use the latest Codex version in its family and the Claude release selected above unless the user or a justified pin specifies a version.

When you write something that starts helpers, it inherits this job: point it at this skill, or give the setting with its reason. A bare model name in a launch line becomes everyone's default within weeks.

## What you hand off

Whether to delegate belongs to `../_shared/agent-orchestration-policy.md`, but your choice of setting starts there. You run at the level someone set for your whole job, and every step you take yourself pays that rate. Long mechanical stretches (hundreds of shell commands, log reading, retries) are the costly part: one long-running session spent nearly all of its responses on single shell commands. Hand those to a cheap helper. The other edge is a lookup with a known target, which takes less to do than to brief, so do it yourself.

## When one family has no room

Codex, Claude and Antigravity run on separate pools of accounts. When a pool has no room, apart from the one move at the end of this paragraph, never auto-switch a session or helper onto another model family, another provider, or an unapproved paid API key — and never silently absorb a Codex-routed code build inside a Claude session just because Codex has no room (doing it yourself on the other family is still an unapproved cross-family switch; only edits smaller than their brief stay with you per "Start here"). Hold the step and surface the pool exhaustion to the lead or Amir so capacity (or an explicitly approved move) is fixed at the source rather than silently burning another pool or changing model behavior. The table above is for choosing the right model when designing a job or getting an independent second opinion, never for automatic failover. One move is not a switch. A helper that can't start on Claude or Gemini for want of room goes to its row's Codex setting where the table already treats Codex as good for it: a build from a spec, whose backup is Sol 6.2 at xhigh, a "room" row, and a row that says "Codex or Gemini". Any other row holds. It doesn't run the other way. When Codex turns a helper away, the work holds and you say so, on a "room" row too, so the shortage gets fixed and not hidden. Until January 1, 2027, a "room" row is the exception, as "Which column" says.

When Amir explicitly approves a temporary cross-family move, use the other column's setting on the same row. For a session that fits no row, Astra 6.3 at xhigh stands in for Opus 5.6 at high, and Sol 6.2 at xhigh for Opus 5.6 at medium or low. Record which model stood in wherever the work records its models, and return to the assigned family once its pool has room.

## Setting it

Pass both a model and a level, every time. A runtime setting somebody chose for one maker's models doesn't carry over to another's. Leave that one at its default. For Claude, use the release selected above. For Codex, check the family's latest version in `~/.codex/models_cache.json`.

- Claude, as under "Starting it". For `aim claude run`, AI Manager selects a subscription, applies managed settings and MCP tools, and records the launch for Token Usage. The helper starts with full permission. Limit a read-only reviewer with `--tools`. Unless it needs a connected service, also pass `--strict-mcp-config --mcp-config '{"mcpServers":{}}'`, with the prompt before them or on standard input, because `--mcp-config` reads whatever follows it as another config file. A `--tools` list without `ToolSearch` loads every service's tool descriptions in full (about 258,000 tokens at the start instead of 14,000). Keep an existing script’s access and session persistence requirements intact.
- A Codex native helper: `spawn_agent` with `model` and `reasoning_effort`.
- A Codex run: the command under "Starting it". Add `-c service_tier="fast"` for Fast, and only when "When speed is worth paying for" in [references/why.md](references/why.md) says so.
- An Antigravity (`agy`) run: the command under "Starting it". Neon (`gemini-4-neon`), Helium (`gemini-helium`) and Hydrogen (`gemini-4-hydrogen`) take `low`, `medium`, `high` and `xhigh`; Carbon (`gemini-4-carbon`) stops at `high`. `agy models` lists what this sign-in can run. Neon at high can take 25 minutes on a build, so give it no short timeout.
- Other hosts, and where a pin stops holding: `../_shared/native-child-capabilities.md`. Check the live tool schema when it and this list disagree.

A fork takes its parent's model and level and can't be lowered, so forking means paying your own rate for the helper. Fork when it truly needs your whole context, and otherwise start it fresh with the setting you chose.

The scores behind the table are in [references/benchmarks.md](references/benchmarks.md), with the date, level and tester of each, and our own earlier runs are in [references/evidence.md](references/evidence.md). When a model arrives or a price moves, the table is set again from the published benchmarks: the `model-eval` package in the [arch_skill repository](https://github.com/aelaguiz/arch_skill/tree/main/skills/model-eval) says how, and [the notes on the December 2026 pass](https://github.com/aelaguiz/arch_skill/blob/main/docs/model-routing-benchmarks/METHOD_2026-12-21.md) show it done once.
