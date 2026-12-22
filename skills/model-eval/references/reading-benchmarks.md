# The published benchmarks, and how to read each one

Last read December 21, 2026. The scores taken from these pages are in `model-routing`'s `references/benchmarks.md`. Pages move and new ones appear, so look for a better test of a kind of work before you settle for one here, and drop a page that has stopped updating.

| Benchmark | What it decides in the table | How to read it | Watch for |
|---|---|---|---|
| [Artificial Analysis, models](https://artificialanalysis.ai/leaderboards/models) | Overall level, cost and minutes for every model at every level; knowledge work; questions with one right answer; how often a model invents an answer | Run `scripts/read_aa.py`. The page shows a few rows and carries the full data inside it | The index is an average. Read the part nearest the work |
| [Artificial Analysis, coding agents](https://artificialanalysis.ai/agents/coding-agents) | Builds, mechanical work, explaining code. Each model runs in its own maker's tool, which is how our helpers run | The same script | The index averages merge, code questions and terminal, so quoting all four counts the work twice. It also counts Claude's handoffs to an older model |
| [Bug Hunt Bench](https://bughunt.productcompass.pm) | Finding a bug's cause | Plain page, scores at each level | 105 planted bugs in two codebases, 3 to 5 runs. New models take a while to appear |
| [MacroscopeBench](https://macroscope.com/benchmark) | Reading a diff for bugs | Plain page | A review company runs it |
| [CodeRabbit's launch reviews](https://www.coderabbit.ai/blog) | Share of known issues found, and how many comments come with them | A post for each launch | It tests inside its own product |
| [Qodex's model reviews](https://qodex.ai/blog) | The same, on 35 pull requests | A post for each launch | Levels differ between models in one table |
| [SWE-rebench](https://swe-rebench.com/) | Fixing fresh issues from real repositories | Plain page; pick the newest window | Usually one level a model |
| OSWorld 2.1 | Operating a computer, the nearest thing to walking a test plan on a device | The makers' launch tables. `osworld.ai` did not load on December 21 | Makers ran it, at their top levels, and some tasks may be in training data |
| [AI Writing Benchmark](https://aiwritingbenchmark.com/leaderboard/) | Short copy | The page carries its data; read the number of comparisons beside each score | A new model can rank high on 2 comparisons |
| [Lingo.dev](https://lingo.dev/en/benchmarks/llm-translation-quality-edition-2) and [Translate Bench](https://translatebench.com/) | Translation | Plain pages | They disagree with each other on some models |
| [Frontier Design Benchmark](https://contralabs.com/frontierdesign/leaderboard) | A record beside the decks and design row, which a person decided | Plain page | It does not overrule the person |
| [Plotly's data analysis test](https://plotly.com/blog/gemini-4-neon-vs-carbon-vs-hydrogen/) | Analyzing a dataset | One post | It compares one maker's models only |

These were looked at and had no scores for current models on December 21: τ-bench, DABstep, DeepResearch Bench, METR's time horizons and FigmaEval. Check them again when a model ships.

`scripts/read_aa.py --out <folder>` writes `aa-models-<date>.csv` and `aa-coding-<date>.csv`, one row for each model and level. If Artificial Analysis changes its page and the script finds nothing, save the page from a browser and pass it with `--models-html` or `--agents-html`, and if that fails too, fix the script instead of copying numbers by hand.
