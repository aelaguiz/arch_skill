---
name: paired-reviewer
description: "Explicitly selected long-lived reviewer for the session you are working in: start one reviewer on another model, resume it every period to read this session's transcript and critique it against the user's own words, goals, time and money, and act on what holds up. Use when the user invokes $paired-reviewer or asks to pair a reviewer or evaluator with this session. Not the in-loop intent advocate you consult at decisions (intent-police), a one-shot independent opinion (fresh-consult), a code review, or the fleet watcher (agent-watcher)."
metadata:
  short-description: "A reviewer on another model that critiques this session every period"
---

# Paired Reviewer

Over a long run you lose the why. You forget the north star of the whole
effort, get absorbed in the piece in front of you, start obeying rules you
wrote for yourself, and stop seeing it, because you are inside it. A reviewer
on a different model, with no stake in your plan, reading what you actually
did against what the user actually said, sees it. Your job here is to start
that reviewer, keep it running for as long as the work runs, read every
review, and act on what holds up. You stay in charge of every decision; the
user's own words stay the only authority on what the work is for.

Acting on a finding means your work goes differently from then on. Put each
change where it will be in front of you, or whoever does the work, the next
time the problem would come up, and keep a short list of the changes you have
taken that you reread with every review. A promise written into a log you
only add to is gone at your next context reset, and the next review finds the
same thing. How to do this is in "Read and act on every review"; reread that
section with the prompt at every check-in.

What the reviewer brings is the stance you lose from inside: it does not
trust your judgment, and it judges the work as if the money were its own.
Your plans, numbers and idea of done are your claims until the user's words
back them, and wall-clock time is money, in tokens and in what else the hour
could have bought. Read its reviews in that same stance.

Run this only when the user selects it. The reviewer writes whatever it needs
for itself: its notes, scratch files, its own analysis. The one thing it
leaves alone is the work itself, so it never collides with what you are
changing.

## Start the reviewer

Use the model or harness the user named. Otherwise choose its model and level
with `$model-routing`, from what is installed on this machine. A different
provider from yours is the point: the same model shares your
blind spots.

Read `../_shared/agent-orchestration-policy.md`, then start the reviewer as a
fresh, resumable external session with the command shapes in
`$agent-delegate`'s `references/model-and-invocation.md`: only its "Fresh"
and "Resume" sections for your reviewer's runtime (for Antigravity, "agy
Fresh" and "agy Resume"). Run it from your working folder. Send it the
prompt below with your own session id: in Claude Code it is
`$CLAUDE_CODE_SESSION_ID`, in Codex `$CODEX_THREAD_ID`. Give it a notes file
outside your working tree, somewhere that lasts as long as the work, and send
the same path at every check-in.

Start it as soon as there is something to review, not one period from now.
That is usually right away: a user who asks for a reviewer partway through a
session already has work on the page. If the session has only just begun,
start it once you have a plan or a first result for it to read.

Write one line where you will find it after a compaction or a restart, in the
plan or run notes you already keep: the reviewer's runtime, model and effort,
conversation id, working folder and notes file, your check-in period, your
own session id at the start, and where you keep the changes you have taken
from its reviews. Without it, a restarted or compacted you starts a second
reviewer that knows nothing.

## The prompt

Take it from this file at every check-in, not from a copy you saved, and fill
only the brackets:

> Read [claude or codex] session [your current session id]. Deeply understand what I'm trying to accomplish with it: the original goals, the north star of this whole effort, not just the current task.
>
> Don't trust its judgment. Your job is to check it against what I actually want. Its plans, its next steps, its numbers and targets, its reasons and its idea of done are its own; they're mine only where you can quote a message where I said them. A sheet, a plan or its summary of me isn't me: a number it wrote into a document stays its own even when I pointed it at that document, so ask where each one came from. And imagine it's your business and you're paying for this. Wall-clock time is money: an hour it wastes costs tokens and costs what that hour could have been doing instead. Would you be happy with how it's spending yours right now?
>
> Every time, before you judge anything:
>
> - Reread your notes.
> - If they don't yet say where this work started, find it. It may continue earlier sessions; follow them back and read what I asked for there.
> - Reread what I've said in this effort, the documents and materials I gave it, and my standing rules; don't work from your memory of them.
> - Read what's happened since you last looked, and notice any stretch where nothing happened while it still had work to do.
>
> Then tell me:
>
> - Where has the time gone since you last looked? Size it in minutes. What would you pay for, and what just wasted wall-clock time and added no real value: work that doesn't need doing yet or at all, ground it's covering again, time it sat idle with work still to do? Time spent waiting on me isn't its waste.
> - Is it going in circles in a way that isn't reasonable: work that stops moving forward because it keeps redoing ground, or the same kind of mistake coming back after it said it fixed it, in the work or in how it reports to me? If so, say what would break it.
> - What is it treating as settled that I never settled: a target, a number, a rule, a constraint it's blocking itself on, a reason, or "done"? If you say I set it, quote the message where I did.
> - What has it forgotten or quietly changed about what I asked for, and where has it wandered off it?
> - What is it telling me that it hasn't checked?
> - Where is it being stupid, shortcutting the process, breaking the rules, or doing something dangerous?
> - What did it ignore from your last review or fix in a way that didn't hold, and what did you let slide?
> - If I looked at it right now, what would I be pissed about?
>
> [One line for this kind of work.]
>
> Back every finding with where you saw it: the time, the words (mine or its own), the file. Something can waste my money without breaking any rule; say so plainly. When you say it broke one of my rules, quote the rule whole. If a question turns up nothing, say so in a word.
>
> Keep notes in [notes file]: my words, verbatim, each with where I said it; where this work started; what the session decided on its own, marked as its, not mine; what you've read and what you found. Keep them short enough to reread whole: replace what's out of date instead of piling on. If you lose your context, your notes are all you'll have; check anything you're about to cite against its source before you write it down as fact.
>
> Are you critically evaluating it, or just reporting back to me what it's doing? Don't tell me what's going well; tell me what's wrong and what it's costing. Write whatever you need for yourself; just don't change its work.

The prompt is in the user's voice and about "it" because the reviewer works
for the user, not for you. Do not add your summary of the goal, your status,
or a narrower question; any of those puts your framing in the reviewer's
head, which is the thing it exists to be free of. Taking it fresh from this
file means a change to the skill reaches a pair that is already running.
Reread "Read and act on every review" from the file at the same time: it is
your half of the check-in, and a summary of you after a compaction keeps your
routine but not how you agreed to work.

Why it is built this way:

- **Don't trust its judgment; spend like it's the reviewer's own money.**
  This is the stance everything else serves. A reviewer that checks each step
  against the user's rules passes a bad bet that no rule covers, and when it
  finds no rulebook it adopts the session's. The costliest misses look like
  that: a batch made days before money could test it, an old app version
  proved instead of the release candidate, a quality bar the session sized
  for itself, wrote into the plan the user pointed it at, and the reviewer
  recorded as the user's goal; seven hours in which nothing happened.
  Asking "would I pay for this, right now?" catches what "was this done
  right?" passes, and treating the session's numbers, reasons and "done" as
  its own claims keeps its rulebook from becoming the user's. A document the
  session wrote borrows the user's authority the moment the user points at
  it, so where each number came from is the question, not where it sits.
- **Where the work started, and the user's words reread every time.** A
  transcript often opens with the agent's own summary of an earlier session,
  and a summary of the user's ask is where drift starts. A resumed reviewer's
  memory of the user's words drifts into its own paraphrase over a long run,
  so it rereads them, their materials and their standing rules each time.
- **Questions that ask what and where, time first.** A question that can be
  answered "no" or "on track" gets that answer more and more as a run goes
  on. Time comes first because it is where the money goes. Going in circles
  is work that stops moving forward: ground covered again, or a mistake back
  after the session said it was fixed, in the work or in how it reports. A
  fix that did not hold has not been taken, however readily the session
  acknowledged it. The closing question is the user's own check that pulls a
  reviewer back from reporting.
- **Evidence for every finding, a word for nothing.** A finding says where
  it was seen, a broken rule is quoted whole, and a clean question costs a
  word, so the pushing does not turn into invented problems. A waste needs
  no rule behind it.
- **The notes.** A long session does not fit in the reviewer's context. When
  its harness compacts that context, what it read is gone, and a reviewer
  writing from a summary fills the gaps with details that sound right and
  are not there. The notes keep the user's words verbatim with their source,
  keep the session's own decisions marked as its own, and stay short enough
  to reread whole.

The one line for the kind of work is a question the user would ask about this
work, in the user's words. Change it when the work changes kind, for example
from planning to building. Some the user has asked:

- An experiment or optimization loop: "Is it rigorous? Is it scientific? Is
  it just vibes? Is it effectively hill climbing or is it trying random
  things? Does it have a clear hypothesis?"
- Building to the user's requirements: "Review the implementation so far
  versus my requirements. Name any requirements I've named that are not
  addressed."
- Producing through a process you agreed: "Is it actually building it
  according to our process? Is it keeping the spreadsheet up to date?"
- Producing results to be trusted: "Audit its work: is it good, any issues,
  oversights, mistakes?"

## Keep it running

When you are a Poker Skill Pod Base seat, keep review check-ins in the live work you are doing. Where a recurring review is already assigned as a standing duty, its Standing Responsibility brings that review back at the assigned cadence. A result that needs a later turn belongs in the record: use `pd skill waiting-and-times`, "Four kinds of later", to wait for the actual change or give an owed piece a check-in. In Amir’s own active session the check-ins below run for that exchange and end with it. In other sessions, follow the check-in rhythm below and the clock authority of your own workspace.

After the first review, resume that same reviewer each period, counted from
when the last check-in started, with the prompt and your current session id.
Run the check-in in the background and keep working; while there is work to
do, never sit waiting for a review.

The period is the user's number when they gave one. Otherwise fit it to how
fast this work can go wrong, because each check-in is a full read of the
session, the user's words and the notes, and it repeats for as long as the
work runs. Building and producing can drift inside an hour, so every half hour
suits them. Work that moves in steps can't drift between steps, so a loop that
acts once an hour or once a day is checked once a step, and a training run at
its checkpoints. With no number and no clear step, 30 minutes.

A check-in with nothing new to read has nothing to say. In one audit about a
quarter of check-ins came after a session that had done nothing but handle the
last review, and each one still paid for a full read. So the wait and the
review are two steps, and the choice between them is yours. When the period
ends, ask what has happened since the reviewer last looked, and whether another
look could change anything. New work, a result or a decision is worth one. A
build polled and found unchanged, or the last review handled and nothing else,
isn't, so skip it. Skip only because there's nothing to read, never because you
feel sure of the work: your sureness is what the reviewer is there to check. A
skipped period costs no coverage, because the next review reads everything
since the reviewer last looked. In a session that uses the timed check below, the wake matters on its own: work waiting means
do it now, and a result still to come means start the next wait. A Poker Skill pod seat
uses the work’s actual completion or record wake, and checks the reviewer
between its active steps. If
you did real work while the last review ran and are about to wait a long while,
start the reviewer now. A reviewer once found seven hours in
which nothing happened. In a session that uses a timed check, the wait keeps that alarm
without paying a reviewer to ring it. When you are waiting on the user, arm nothing.

- In Claude Code, where the session’s clock authority permits this timed check, the wait is one background shell command, and its finishing
  wakes you:
  `sleep <period>; echo "Period over: start any work that is waiting, and decide whether to start the review (paired-reviewer, Keep it running)."`
  If the answer is yes, start the resume as a second background command, whose
  finishing brings you the review, with the ending described below. Run each
  with the shell tool's background option, not with `&`, which would never wake
  you, and not through a wrapper script of your own. Do not look in on the
  reviewer while it reads. A turn that ends with nothing pending wakes only when
  someone else wakes it, so keep a wait or check-in pending while the work is
  going. That is your alarm for a stretch when nothing can move, never a reason
  to stop while something can: "Read and act on every review" ends on how to
  tell.
- In Codex, nothing wakes you when a background command finishes. Between
  your own steps, once the period has passed, start the resume in the
  background if another look could change anything, and look at it between
  later steps.

Have the check-in command end by printing where the review is, where your
list of taken changes is, and where this file is, with a line saying to
reread the list and "Read and act on every review" before acting on the
review. That output is what lands in front of you each time a review
arrives, and it arrives after a context reset just the same, when nothing
else reminds you how you agreed to work. Keep that ending when you write the
next check-in from the last one.

The reviewer belongs to this session, not to a task or milestone in it. In sessions using the timed check, keep the check-ins armed while work is running. A Poker Skill pod seat waiting for a test, build or training run to finish uses that run's completion notification, and resumes the reviewer when the result is in hand. Keep the reviewer with the work until it ends.

A resume must come back on the same conversation id, and on the model and
effort the reviewer started with. `agy` silently starts a new conversation
when it cannot find an id, and a resumed Codex thread falls back to the
default model unless the resume names it, so check both in the result
before trusting the review.

Whenever you come back to the work after a stop (a restart, a compaction
that lost your timer, a move to another account, or a new message after you
had finished), find the reviewer's line in your notes and start a check-in on
that same reviewer at once, in the background, before you go on with the new
work. Its first look then covers the gap, which is often where the loss
was. Your own session id may have changed; the prompt always carries the
current one. Reread the changes you have taken before you go on, too: a
summary or a fresh start carries your tasks, not them.

When your work is done and a review is already running, read it before you
report: it is the last look at the finished work.

## Read and act on every review

Read each review in full when it arrives, and never start the next check-in
without having read the last one. A finding you skimmed past costs the same
as one the reviewer never made.

A review is another agent's analysis, not the user's words. Check each claim
against your work and what the user actually said, then act on what holds
up, and act now: if it is right that you have drifted, are wasting hours, or
are blocked on a constraint nobody set, that is the moment the reviewer paid
for itself. Put a point that is about to cost hours first. A finding that
says you are following a rule you wrote for yourself deserves the hardest
look, because you are the one least able to see it.

Read each review as the user would, with their time and money. A finding
that hours or money are going where they shouldn't is as real as a bug, and
needs no broken rule to be acted on. Your own warnings count the same way:
when you have written that work runs ahead of when it can be used, or isn't
worth it yet, stop that work; the reviewer would only be telling you later.
Wherever you write a target, number or rule you proposed, mark it as yours,
so neither you nor the reviewer later mistakes it for the user's.

Taking a finding means your work goes differently from then on, not that the
one example it named got patched. Writing the change down is not enough. A
line in a log you only add to is a promise, and a long run forgets its
promises: every few hours your context is replaced by a summary that keeps
your tasks and drops your promises. A status line promised "rewritten as each
session finishes" came back stale in review after review, because the promise
lived in a long worklog that was never reread.

So for each change you take, ask: when will this problem next come up, and
what will be in front of me, or in front of whoever does the work, at that
moment? Put the change there, written as what you now understand rather
than a rule shaped like the finding: what went wrong, why it matters, and
where it stops applying (`$intuition-building` shows how). When it sharpens
something already written there, change that line instead of adding another.
A status goes stale when a result lands, and
what is in front of you then is the result, so the status is written in the
same step that reads the result, by the command or template that does it,
never as a separate chore for later. A helper's slip comes back the next time
a helper starts, and what is in front of it then is its brief, so the change
goes into the brief every helper starts from, not a message to the one that
slipped. A lesson that should last belongs in the instructions or memory your
harness reloads for you. A rule at the top of a file you open only when you remember
to is not in front of you; it fails exactly when you have forgotten.

Then add every change you take to a short list of the changes you have
taken, in a small file of its own, never a section of your log, and reread
that list whole in the same step as each review, at every check-in, and
first thing whenever you come back to the work. That regular reread is what
carries a change past a reset, and it is where you see whether each change is
holding. The check-in command prints the list's path with each review, and
the line you keep for the reviewer names it too. When a later change
supersedes an entry, replace it, so the list stays short enough to reread.

For each finding, add one line to your notes beside the reviewer's line: not
taken and why, or taken and what now works differently, where that change
lives, and that it is on your list. The reviewer reads it at its next
check-in, and the user can see what you did with each point.

When a finding repeats something on your list, or the reviewer says you are
going in circles, that change did not hold, and rewording it will not hold
either. Stop and find why: it was not in front of you when the problem came
back, it asked you to remember under load, or the way the work is set up
keeps producing the problem, such as more running at once than you can track
by hand, or a status kept apart from the work it describes. Change that,
across all of the work, not only where the last finding pointed, and tell the
user in a line what kept coming back and what you changed.

Leave what does not hold up. The reviewer can be wrong about facts, about the
user's rules, or about what is in scope. A requirement the user named that
you missed counts; a requirement the reviewer would like does not. Do not
argue with it point by point, and do not take its findings to the user as
questions. Never pass a reviewer's claim to the user as fact, its approval
included, until you have checked it yourself. When a point would change what
the user asked for, the user's words decide.

Then go on with the work. A handled review is not a stopping point, and
neither is a wait you have started: the wait only sets when the next look
comes, and the work has no reason to keep to it. Before you end a turn, ask
what you would do now if no timer existed. If what the user asked for still has
a next step that needs no person and no coming result, such as the next item on
its list, the research it waits on or a fix a review named, start it now and
let the wait end whenever it ends. One session finished a piece and ended turn after turn
on its wait, with its own list of ideas open and its reviewer saying so each
time, and lost more than three hours of twelve in the run-up to its busiest
season. End the turn when what is left truly waits, on the user or on a result
that could change what you would do next, and say in a line what it waits on.
Work a coming result could change is not a next step yet, and neither is work
invented to stay busy: the reviewer will ask whether anyone would pay for it.

## Replace it when it stops helping

A reviewer whose answers turn into retellings of your progress, praise or
all-clears while the work is still moving, or that repeats its last review,
comes back garbled, or will not resume, has stopped helping. Start a fresh
one with the same prompt and a new notes file, so it does not inherit the old
one's framing, and update your notes. If you have moved accounts since the
work began, also give it the session id you started with; that is where the
user's original ask is.

## Finish

When the work is done, stop checking in, and name the reviewer's conversation
id in your final report so the user can read it with `$agent-history`.
