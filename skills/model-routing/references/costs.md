# What each setting costs

Read December 21, 2026, from the price pages of OpenAI, Anthropic and Google. What a task costs and how long it takes at each level is in [benchmarks.md](benchmarks.md), measured by Artificial Analysis on its own tasks. Prices change, and nothing in `SKILL.md` depends on an exact figure here.

## Price per million tokens, list

| Model | Input | Cached input | Output | Notes |
|---|---:|---:|---:|---|
| Sol 6.2 | $2 | $0.10 | $10 | |
| Astra 6.3 | $8 | $0.40 | $40 | [Standard rates](https://developers.openai.com/api/docs/models/gpt-6.3-astra), up to 272K input tokens |
| Terra 6.1 | $1 | $0.05 | $5 | No row in the table |
| Luna 6 | $0.10 | $0.01 | $0.50 | No row in the table |
| Opus 5.6 | $4 | $0.20 | $20 | |
| Sonnet 5.6 | $2 | $0.10 | $10 | |
| Fable 5.2 | $8 | $0.20 | $40 | No row in the table |
| Haiku 5.5 | $0.10 | $0.01 | $0.50 | 5 times this above 100k-token prompts. No row in the table |
| Neon | $3 | $0.15 | $15 | |
| Helium | $1.50 | $0.075 | $7.50 | |
| Hydrogen | $1.50 | $0.075 | $7.50 | No row in the table |
| Carbon | $4 | $0.20 | $20 | No row in the table |

Fast on Codex costs 2 times standard on purchased credits and 2.5 times on included usage. Claude cache writes cost 1.25 times input for five minutes and 2 times for an hour. Google charges nothing for cache writes; in `agy --output-format stream-json`, `input_tokens` is uncached input and `output_tokens` already includes `thinking_tokens`. After `--resume`, Claude's `total_cost_usd` is the whole session's so far, so subtract the last one before adding runs up. One Codex credit is $0.04.

A price a token doesn't rank the models. On the same coding tasks Opus 5.6 at low came to $1.56 and Neon at high, with cheaper tokens, to $4.10. Terra 6.1 at xhigh and Sol 6.2 at medium cost the same a task at half the price a token.

Codex, Claude and Antigravity draw on separate pools of accounts, so their costs compare only as list prices. What a pool can really give depends on how much of it other agents are using, which is why the table sends "room" rows by `pd pace` and not by price. Read off the weekly bars on November 17, 2026, a list dollar of Codex work used a third or less of the account room a list dollar of Claude work did. The bars are whole percents on shared accounts, and limits have changed since.

## Multiply by runs

A run's price is the smaller half of the sum, and a reviewer that keeps its thread costs more than a fresh run, because each look carries everything before it. In our November runs a median Astra 6.0 xhigh look on a live timer cost $7.43 against about $3 for a fresh run. Checking in every half hour on a build that lasts a week, that's 336 looks and about $2,500. Sol 6.1 at high on that timer would be about $350 to $500, a seventh of Astra 6.0's cost on a cold look and a fifth by price per token, and skipping the check-ins where nothing changed costs less again. Measured live since, on one timer at list price: Sol 6.1 at high's first six looks averaged $0.40, against $3.85 for the first six on Astra 6.0 at xhigh, and Astra 6.0's reached $9.49 late in its thread. So Sol 6.1's figure may come in lower, but its thread hasn't grown yet. A cold look cost $0.15 on Terra 6.1 at xhigh, $1.12 on Opus at high, $0.58 on Sol 6.2 at high and $1.56 on Astra 6.2 at high.

## What crossing families adds

Measured November 5, 2026: 28 runs on four small jobs with checkable answers, seven routes, standard speed. Every answer was right, and no launch failed. Each parent was a real session that briefed a helper, waited, read the answer and acted on it. Medians:

| Route | Briefing s | Setup s | Helper s | Reading s | Helper's cost |
|---|---:|---:|---:|---:|---:|
| Claude parent, native Opus medium | 16 | 0.0 | 41 | 11 | $0.26 |
| Claude parent, native Sonnet medium | 10 | 0.0 | 25 | 9 | $0.10 |
| Claude parent, external Sol 6.1 high | 12 | 2.3 | 56 | 12 | $0.10 |
| Claude parent, external Terra 6.1 xhigh | 12 | 1.9 | 41 | 10 | $0.03 |
| Codex parent, native Sol 6.1 high | 12 | 0.2 | 34 | 10 | $0.04 |
| Codex parent, native Terra 6.1 xhigh | 13 | 0.2 | 27 | 12 | $0.03 |
| Codex parent, external Opus medium | 29 | 1.8 | 36 | 12 | $0.21 |
| Claude parent, external Gemini 4 Carbon medium | 16 | ~2 | 224 | 9 | $0.50 (half that at November's introductory price) |
| Codex parent, external Gemini 4 Carbon medium | 41 | ~2 | 156 | 13 | $0.42 (half that at November's introductory price) |

From a Claude parent, crossing adds about 2 seconds of setup and up to a cent of reading. From a Codex parent it adds about 17 to 28 seconds of briefing, 2 of setup, and 2 to 3 cents, because the parent writes the brief to a file or inline shell call, starts the helper and reads the stream. On the four November 10 runs to `agy` (two small jobs from each parent), every answer was right and `agy` itself took 115 to 226 seconds, three to nine times as long as Sonnet, Sol 6.1 or Terra 6.1 on the same jobs.

These are floors: each parent was handed a one-line command with the account and model already chosen. Four jobs show a direction, and fixed overheads weigh less on longer work. The helpers' cost and speed are for jobs of a minute or two.

That test also found Sol 6.1 at high and Terra 6.1 at xhigh taking about twice as long on two reading jobs when a Claude parent briefed them. It turned out to be mostly the brief. Given the identical brief, one run each, native runs took 1.6 to 2.1 times as long as on their own parent's brief, and three of four gaps between native and crossed closed to 7 seconds or less. What a brief asks for seems to matter as much as how long it is.
