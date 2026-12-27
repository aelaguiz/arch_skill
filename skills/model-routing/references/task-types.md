# What stands behind each row

Read December 21, 2026. The settings are in the table in `SKILL.md`, and this page holds the reasons, so a setting is written once. The scores are in [benchmarks.md](benchmarks.md), with the level and tester of each. "Our runs" means our own tests of October and November 2026, on earlier versions, in [evidence.md](evidence.md).

A row is firm when a benchmark tests that work on these versions at these levels. It is a lead when the benchmark tests something near it, or when a model hasn't been scored there yet. It is a carry-over when no benchmark covers the work and the setting comes from our runs.

## Code

**Mechanical work, and a well-defined bug. Firm.** Sonnet 5.6 and Sol 6.2 at medium score 50 and 45 on the coding index for about 60 cents a task. Helium at xhigh reaches 50 for $1.72. Terra 6.1 at xhigh held the Codex side of these rows until December 21: a task on it costs the same as on Sol at medium, takes twice as long, and it fixed 11 planted bugs of 105 against 46. Our runs had only two small jobs here, all right on every setting, and in those Sonnet at medium was quickest.

**Build from a full spec, one piece or several. Firm on code, a lead on long briefs.** The merge score asks whether a maintainer would take the change. Opus 5.6 gets 54 at low, 53 at medium, 54 at high and at xhigh, so the level above low buys nothing there. Sol 6.2 at xhigh and Helium at xhigh get 40. What the benchmark can't show is a brief with dozens of rules no test sees. On three of those, in our runs, Sol 6.2 at xhigh was ready to merge after one fix round on two, and Opus 5.5 at low had dropped rules on many kinds of work. That is why the skill sends a brief like that to high and has you read every low build against its brief.

**New feature with open design calls. A lead.** The level is for the calls, which no benchmark scores. Opus goes first on its merge score. Our runs never covered this kind.

**Find a bug's cause. Firm for Codex and Gemini, open for Opus 5.6.** Planted bugs found and fixed, of 105: Astra 6.3 at high 60, Neon at high 58, Sol 6.2 at high 50 and at xhigh 49. Opus 5.5 at high got 32, and 5.6 isn't on that board. Its terminal and code-question scores are strong, so this may change the day it is.

**Explain how code behaves. Firm.** Questions about a repository: Opus 5.6 at low 60 and at medium 57, Neon at high 59 and at xhigh 68, Sol 6.2 at high 50. In our runs Opus 5.5 collapsed at low on this kind. 5.6 does not.

**Review code or a plan against its spec. Firm on code, a carry-over on plans.** At high, Opus 5.6, Sol 6.2, Astra 6.3 and Neon sit between 80 and 82 on one benchmark of real pull requests, and on another Opus and Sol find the same share of known issues. So who wrote the change picks the reader. For a plan, our runs had Sol at high matching its own xhigh.

**Second opinion, once. A lead.** Neon at high found the most known issues of four models on 35 pull requests (97 of 130) with half of Astra 6.3's comments, and Astra 6.3 found 95. Neon takes the third-maker slot from Carbon, which scores the same for twice the money and twice the time.

**Walk a test plan on a device. A lead.** The nearest test is operating a desktop: at their top levels Opus 5.6 90, Neon 88, Astra 6.3 87, Sol 6.2 78, Terra 6.1 74. Those figures come from Anthropic and Google, at levels above the row's, and none of it is a phone.

## Knowledge

**Gather material. Firm.** Across all of Artificial Analysis's tests Opus 5.6 at low beats Sonnet 5.6 at high for the same money, 59 against 54, so Sonnet stops at medium, where it is half the price. You do the thinking on what comes back.

**Research, and checking facts against sources. A lead.** The setting has to hold many documents and not make things up. On the questions it couldn't answer, Neon at high made one up 14% of the time, Opus 5.6 at medium 35%, Sol 6.2 at high 60%. That test gives no sources to look in, so it counts most where nobody will open the source behind an answer. Sol moved up from low because on hard questions it scores 34 at low and 58 at high. Our runs had found its earlier version level from high to low.

**Bring text in line with the facts. A carry-over.** Our runs had Opus holding at medium on three documents. Sol 6.2 at medium takes over from Terra for the reasons under mechanical work.

**Analyze a dataset. A lead.** Neon and Hydrogen answered all 43 questions of a charting company's test and Carbon 42. The other makers' models weren't run at these versions. Our runs had Opus and Sol holding at medium.

**Work out a problem with one right answer. Firm.** Hard exam questions: Opus 5.6 at medium 71, Neon at high 68, Sol 6.2 at xhigh 62, at medium 51 and at low 34. Sol's step from high to xhigh costs 8 cents a task.

**Technical plan or system design. A carry-over.** No benchmark. On two real plans of ours, scored on 21 things the real ones got wrong, Astra 6.2 at xhigh did best, Sol 6.2 at high came within two points at a fifth of the cost, and Opus 5.5 at high was last or tied for last. For a plan that crosses a server, an app and a deploy, get a second one from Astra 6.3 at xhigh.

**Check in on running work. A carry-over.** Our 20 saved check-ins, in "Which reviews need deep thinking" in [why.md](why.md).

## Words, pictures and sound

**Copy and translation stay off Codex, whatever a benchmark says.** Amir decided both on December 27, 2026, after Codex sessions reworded about 60 English app lines and 1,870 translated ones: "Codex writes shit copy", and "especially marketing copy cannot go through Codex". The scores below are kept for the record. They don't reopen either row.

**Short copy. A lead.** Helium and Sol 6.2, both at high, lead the one writing benchmark that covers them, with an AI judge. Opus 5.6 had two comparisons there and Sonnet 5.6 four, too few to read. In our runs Sol held at medium and fell hard at low.

**Translate text. A lead.** Sol 6.2 scores above Opus 5.5 on both translation benchmarks. Neon scores above Sol on one and below Opus 5.5 on the other. Opus 5.6 is on neither. In our runs Sol 6.1 misled on 2 of 5 translations under a glossary and a width limit, so have the check script run whoever translates.

**Deck, slides, visual design. A person's ruling.** It stays with Claude because the people who read our decks judged the others' work, and a benchmark doesn't overrule that. For the record: in blind votes on designs Astra 6.3 is first at 1885, human designers sit at 1767 and Opus 5.5 at 1709. Opus 5.6 hasn't been rated.

**Watch a video or listen to audio. Firm on what is possible, open on quality.** On December 21, 2026, Neon through `agy` and Astra 6.3 through Codex were each given a four-second clip and named its colors, the second they changed and the tone. Claude takes images only, so for a Claude helper someone has to cut frames first.

## No benchmark covers these

Labelling by a codebook, judging images against a standard, reading a document cold, judging writing against a standard, and building a content item through its steps. All five are carry-overs from our runs, at 4 to 6 tasks a kind. Two things moved on December 21 without a test of the kind itself: Sol went from low to medium on images, because its low scores fall so far everywhere else, and Sol at medium took Terra's place on the cold read. Amir took our lessons, puzzles, website and app listings off Codex on December 27, 2026, whatever these runs scored: "I don't want it messing with our actual content of our lessons, puzzles, our website, or app listings."
