# What the published benchmarks say

Read December 21, 2026. These scores set the table in `SKILL.md`. A score belongs to one model at one level, in one tool, on one date, so a figure here carries its level wherever the tester gave one, and a new release starts from nothing until it is scored.

Rows for Neon, Helium, Carbon and Hydrogen are Gemini 4 Neon, Gemini Helium, Gemini 4 Carbon and Gemini 4 Hydrogen.

## Artificial Analysis, at every level

An independent tester that runs each model itself. Read from its [models page](https://artificialanalysis.ai/leaderboards/models), Intelligence Index v5.1. Cost is list price and minutes are the time a task took, averaged over its tests.

- **Index**: its overall score, 0 to 100.
- **Briefcase**: professional work across many files (memos, decks, spreadsheets), as an Elo rating.
- **Terminal**: Terminal-Bench 4.1, finishing a job in a terminal, percent.
- **Merge**: FrontierCode 2.0, would a maintainer merge the change, percent.
- **Workflows**: AutomationBench, business processes across several tools, percent.
- **Hard questions**: HLE-Diamond, exam questions with one right answer, percent.
- **Doesn't invent**: of the questions it failed to answer correctly, the percent where it said so and did not make an answer up.

| Model | Level | Index | $ a task | Minutes | Briefcase | Terminal | Merge | Workflows | Hard questions | Doesn't invent |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Opus 5.6 | low | 59 | 1.44 | 4.2 | 1616 | 65 | 54 | 79 | 69 | 64 |
| Opus 5.6 | medium | 59 | 1.62 | 4.6 | 1647 | 66 | 53 | 82 | 71 | 65 |
| Opus 5.6 | high | 61 | 2.20 | 5.7 | 1678 | 68 | 53 | 84 | 73 | 65 |
| Opus 5.6 | xhigh | 62 | 3.48 | 8.7 | 1702 | 69 | 53 | 86 | 75 | 64 |
| Opus 5.6 | max | 65 | 11.56 | 26.2 | 1758 | 73 | 51 | 92 | 76 | 69 |
| Sonnet 5.6 | low | 46 | 0.56 | 2.6 | 1428 | 46 | 45 | 74 | 51 | 58 |
| Sonnet 5.6 | medium | 49 | 0.74 | 3.5 | 1496 | 52 | 48 | 74 | 54 | 57 |
| Sonnet 5.6 | high | 54 | 1.42 | 5.9 | 1605 | 57 | 52 | 79 | 60 | 61 |
| Sonnet 5.6 | xhigh | 57 | 2.83 | 10.4 | 1666 | 62 | 51 | 80 | 64 | 61 |
| Sonnet 5.6 | max | 59 | 7.89 | 22.0 | 1732 | 63 | 49 | 83 | 66 | 65 |
| Fable 5.2 | low | 51 | 3.74 | 7.0 | 1559 | 54 | 38 | 64 | 61 | 44 |
| Fable 5.2 | medium | 54 | 4.61 | 8.7 | 1617 | 54 | 41 | 63 | 66 | 42 |
| Fable 5.2 | high | 58 | 11.00 | 18.8 | 1672 | 60 | 49 | 69 | 74 | 42 |
| Fable 5.2 | xhigh | 59 | 18.26 | 30.5 | 1731 | 62 | 48 | 71 | 76 | 40 |
| Fable 5.2 | max | 62 | 32.63 | 51.4 | 1778 | 62 | 49 | 81 | 80 | 41 |
| Astra 6.3 | low | 39 | 0.41 | 1.2 | 1168 | 48 | 23 | 61 | 46 | 49 |
| Astra 6.3 | medium | 54 | 1.20 | 3.0 | 1486 | 61 | 45 | 71 | 56 | 50 |
| Astra 6.3 | high | 58 | 2.39 | 5.1 | 1644 | 64 | 45 | 78 | 66 | 47 |
| Astra 6.3 | xhigh | 59 | 3.37 | 7.5 | 1689 | 67 | 45 | 80 | 69 | 42 |
| Astra 6.3 | max | 62 | 8.06 | 16.3 | 1748 | 66 | 48 | 82 | 74 | 36 |
| Sol 6.2 | low | 36 | 0.22 | 2.1 | 1230 | 38 | 31 | 53 | 34 | 34 |
| Sol 6.2 | medium | 48 | 0.47 | 4.1 | 1492 | 54 | 41 | 65 | 51 | 39 |
| Sol 6.2 | high | 51 | 0.65 | 5.8 | 1536 | 58 | 40 | 67 | 58 | 40 |
| Sol 6.2 | xhigh | 52 | 0.73 | 6.7 | 1571 | 55 | 43 | 69 | 62 | 44 |
| Sol 6.2 | max | 54 | 1.14 | 11.3 | 1607 | 60 | 44 | 69 | 64 | 45 |
| Terra 6.1 | low | 25 | 0.08 | 1.6 | 1032 | 15 | 24 | 53 | 25 | 58 |
| Terra 6.1 | medium | 34 | 0.20 | 4.1 | 1193 | 32 | 34 | 57 | 31 | 60 |
| Terra 6.1 | high | 38 | 0.31 | 5.8 | 1264 | 43 | 38 | 60 | 35 | 63 |
| Terra 6.1 | xhigh | 41 | 0.46 | 8.6 | 1332 | 46 | 37 | 62 | 42 | 63 |
| Terra 6.1 | max | 47 | 1.08 | 18.1 | 1396 | 57 | 42 | 64 | 47 | 66 |
| Neon | low | 39 | 1.02 | 3.5 | 1292 | 33 | 27 | 70 | 54 | 81 |
| Neon | medium | 50 | 2.18 | 7.5 | 1517 | 55 | 37 | 78 | 64 | 84 |
| Neon | high | 57 | 4.39 | 13.6 | 1627 | 64 | 43 | 87 | 68 | 86 |
| Neon | xhigh | 59 | 7.52 | 20.3 | 1691 | 65 | 44 | 89 | 71 | 86 |
| Helium | low | 25 | 0.21 | 1.1 | 1197 | 10 | 10 | 61 | 34 | 70 |
| Helium | medium | 40 | 0.91 | 3.1 | 1518 | 39 | 24 | 70 | 45 | 80 |
| Helium | high | 50 | 2.28 | 6.5 | 1652 | 58 | 37 | 80 | 57 | 84 |
| Helium | xhigh | 55 | 3.80 | 11.5 | 1753 | 62 | 40 | 85 | 65 | 82 |
| Carbon | low | 50 | 8.01 | 19.3 | 1567 | 62 | 30 | 76 | 62 | 80 |
| Carbon | medium | 53 | 7.53 | 20.9 | 1602 | 62 | 40 | 77 | 67 | 96 |
| Carbon | high | 55 | 8.80 | 23.8 | 1611 | 66 | 41 | 78 | 69 | 89 |
| Hydrogen | low | 22 | 0.41 | 1.4 | 947 | 7 | 9 | 53 | 32 | 81 |
| Hydrogen | medium | 36 | 0.90 | 3.7 | 1295 | 28 | 32 | 69 | 48 | 88 |
| Hydrogen | high | 47 | 2.17 | 8.1 | 1496 | 56 | 36 | 79 | 55 | 91 |
| Hydrogen | xhigh | 50 | 3.61 | 12.8 | 1563 | 55 | 39 | 85 | 59 | 92 |

## Coding, each model in its own maker's tool

From its [coding agents page](https://artificialanalysis.ai/agents/coding-agents): Claude in Claude Code, OpenAI's models in Codex, Google's in Antigravity (`agy`). The index is the average of the three columns after it, so counting all four as votes counts the same work twice. This is the closest published test to a helper building something, and where it disagrees with the table above, this one is nearer our work.

| Model | Level | Index | Merge | Code questions | Terminal | $ a task | Minutes |
|---|---|---:|---:|---:|---:|---:|---:|
| Opus 5.6 | low | 58 | 54 | 60 | 59 | 1.56 | 13 |
| Opus 5.6 | medium | 58 | 53 | 57 | 63 | 1.64 | 15 |
| Opus 5.6 | high | 59 | 54 | 58 | 65 | 2.06 | 18 |
| Opus 5.6 | xhigh | 60 | 54 | 58 | 67 | 3.11 | 24 |
| Opus 5.6 | max | 60 | 53 | 58 | 69 | 10.92 | 65 |
| Sonnet 5.6 | low | 48 | 43 | 48 | 54 | 0.51 | 13 |
| Sonnet 5.6 | medium | 50 | 43 | 51 | 57 | 0.66 | 15 |
| Sonnet 5.6 | high | 54 | 51 | 52 | 58 | 1.00 | 18 |
| Sonnet 5.6 | xhigh | 57 | 51 | 56 | 65 | 1.68 | 24 |
| Sonnet 5.6 | max | 57 | 50 | 54 | 68 | 3.93 | 42 |
| Fable 5.2 | low | 48 | 31 | 60 | 53 | 2.49 | 13 |
| Fable 5.2 | medium | 53 | 36 | 64 | 60 | 2.89 | 15 |
| Fable 5.2 | high | 58 | 49 | 62 | 64 | 7.51 | 31 |
| Fable 5.2 | xhigh | 58 | 49 | 62 | 64 | 15.47 | 53 |
| Fable 5.2 | max | 56 | 44 | 60 | 63 | 44.22 | 130 |
| Astra 6.3 | low | 34 | 26 | 33 | 44 | 0.52 | 6 |
| Astra 6.3 | medium | 50 | 40 | 47 | 63 | 1.05 | 8 |
| Astra 6.3 | high | 54 | 44 | 50 | 67 | 2.15 | 10 |
| Astra 6.3 | xhigh | 54 | 43 | 52 | 66 | 3.35 | 14 |
| Astra 6.3 | max | 55 | 45 | 55 | 66 | 6.20 | 23 |
| Sol 6.2 | low | 37 | 28 | 42 | 41 | 0.33 | 7 |
| Sol 6.2 | medium | 45 | 36 | 50 | 50 | 0.57 | 8 |
| Sol 6.2 | high | 48 | 38 | 50 | 54 | 0.76 | 11 |
| Sol 6.2 | xhigh | 50 | 40 | 51 | 58 | 0.90 | 13 |
| Sol 6.2 | max | 49 | 42 | 46 | 58 | 1.22 | 18 |
| Terra 6.1 | max | 49 | 41 | 54 | 50 | 1.53 | 28 |
| Neon | high | 55 | 41 | 59 | 65 | 4.10 | 23 |
| Neon | xhigh | 59 | 43 | 68 | 65 | 6.86 | 30 |
| Helium | low | 14 | 9 | 19 | 14 | 0.22 | 4 |
| Helium | medium | 34 | 24 | 31 | 47 | 0.63 | 8 |
| Helium | high | 47 | 35 | 46 | 60 | 1.27 | 14 |
| Helium | xhigh | 50 | 40 | 51 | 60 | 1.72 | 16 |
| Carbon | high | 56 | 38 | 64 | 65 | 9.75 | 34 |
| Hydrogen | high | 50 | 38 | 55 | 59 | 2.24 | 20 |
| Hydrogen | xhigh | 52 | 37 | 60 | 60 | 4.45 | 32 |

Terra 6.1 was run there only at max. On these runs Claude's safeguards handed the work to an older Opus on 20 to 22 of Opus 5.6's 198 terminal attempts and 23 to 33 of its 372 code questions, depending on the level, and on none of its 396 merge attempts. For Sonnet 5.6 it was 12 to 14 of 198 and 22 to 38 of 372. The scores include those handoffs. No Codex or Gemini run had one.

## Finding bugs and reviewing code

**[Bug Hunt Bench](https://bughunt.productcompass.pm)**: 105 real bugs planted in two codebases, each model in its own tool, one round to find and fix what it can. Average of three to five runs. Opus and Sonnet 5.6 are not on it yet.

| Model | Low | Medium | High | Xhigh | Max |
|---|---:|---:|---:|---:|---:|
| Astra 6.3 | 50 | 52 | 60 | 63 | 65 |
| Neon | 30 | 44 | 58 | 60 | |
| Carbon | 46 | 56 | 57 | | |
| Sol 6.2 | 36 | 46 | 50 | 49 | 55 |
| Helium | 9 | 26 | 43 | 45 | |
| Opus 5.5 | 22 | 30 | 32 | 36 | 42 |
| Terra 6.1 | 6 | 7 | 10 | 11 | 41 |

**[MacroscopeBench](https://macroscope.com/benchmark)**: bugs in real pull requests, scored on both how many are found and how much is noise. At high: Sonnet 5.6 84, Opus 5.6 82, Terra 6.1 82, Sol 6.2 82, Astra 6.3 82, Neon 80, Hydrogen 77. Opus 5.6 at low 80. Astra 6.3 at low 74 and Sol 6.2 at low 73.

**[CodeRabbit](https://www.coderabbit.ai/blog/claude-opus-sonnet-5-6-code-review)**, a review company testing inside its own product: Opus 5.6 finds 73% of known issues at low and 76% at high, the same at high as Sol 6.2. Sonnet 5.6 finds 70%. Comments a pull request at high, and the share that matched a known issue: Opus 5.6 20 and 39%, Opus 5.5 12 and 55%, Astra 6.3 29 and 25%, Sol 6.2 31 and 28%.

**[Qodex](https://qodex.ai/blog/gpt-6-3-astra-review)**: 35 pull requests with 130 known issues. Neon at high found 97 with 11 comments a pull request, Astra 6.3 at high 95 with 23, Fable 5.2 at medium 91 with 9, Opus 5.5 80 with 7.

**[SWE-rebench](https://swe-rebench.com/)**: fresh issues from real repositories, all at high, no 5.6 yet. Neon 83%, Astra 6.3 79%, Fable 5.2 78%, Sol 6.2 73% for $0.51 a task, Opus 5.5 68%.

## Operating a computer, long documents, data

**OSWorld 2.1**: real desktop tasks, partial credit, each model at its top level. From [Anthropic's launch table](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6): Opus 5.6 90, Fable 5.2 90, Sonnet 5.6 89, Neon 88, Astra 6.3 87, Sol 6.2 78. From Google's and OpenAI's own tables: Carbon 82, Hydrogen 78, Terra 6.1 74. Makers ran these, and at least 22 of the 82 tasks may have been in training data.

**Long professional documents**, a part of Artificial Analysis's tests, percent right at high: Astra 6.3 46, Sol 6.2 43, Opus 5.6, Neon, Terra 6.1, Hydrogen and Fable 5.2 all 42, Carbon 41, Sonnet 5.6 39, Helium 36.

**GraphWalks**, following links through 256,000 to 1 million tokens, Google's figures: Carbon 96, Neon 95, Helium 87, Sol 6.2 80, Terra 6.1 76, Opus 5.5 67.

**[Plotly's data analysis test](https://plotly.com/blog/gemini-4-neon-vs-carbon-vs-hydrogen/)**: 43 questions with known answers. Neon 43, Hydrogen 43, Carbon 42. It compares Gemini models only.

## Writing, translation, design

**[AI Writing Benchmark](https://aiwritingbenchmark.com/leaderboard/)**: which of two texts an AI judge prefers, all at high. Helium 96 on 70 comparisons, Sol 6.2 96 on 543, Astra 6.3 91 on 421. Sonnet 5.6 shows 91 on 4 comparisons and Opus 5.6 83 on 2, which says nothing yet about either.

**[Lingo.dev](https://lingo.dev/en/benchmarks/llm-translation-quality-edition-2)**, translation errors marked by AI judges: Sol 6.2 98.0, Fable 5.2 97.6, Terra 6.1 97.2, Opus 5.5 96.4, Carbon 95.9, Neon 95.6, Hydrogen 93.9. **[Translate Bench](https://translatebench.com/)**: Fable 5.2 80, Neon 79, Astra 6.3 77, Sol 6.2 75, Hydrogen 74, Opus 5.5 72, Terra 6.1 68. No 5.6 on either.

**[Frontier Design Benchmark](https://contralabs.com/frontierdesign/leaderboard)**, blind votes between designs: Astra 6.3 1885, human designers 1767, Fable 5.2 1748, Opus 5.5 1709, Neon 1522, Hydrogen 1395, Carbon 1379. Opus 5.6 is not rated. On how finished a document looks, inside Briefcase, Helium at xhigh is first at 1884, then Astra 6.3 at max at 1802, and Opus 5.6 is 1766 at max and 1667 at high.

## Reading these without being fooled

- **Compare levels as well as names.** Leaderboards show a maker's best level, often `max`, which the table leaves out for its cost.
- **A score can rest on almost nothing.** Look for the count behind it before you use it, as with Opus 5.6 on writing above.
- **See who ran the test.** Scores from a maker or a company selling a product around one model are a lead, and an independent run of the same thing outranks them.
- **A few points is a tie.** Two identical runs differ by that much. Here a setting moved only where the gap was wide, or where it was even and the cost or time was not.
- **Cost and minutes are the tester's tasks.** Use them to compare settings, and expect your own job to cost something else.
