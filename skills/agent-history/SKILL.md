---
name: agent-history
description: "Find and read Claude Code, Codex, native Antigravity (agy), Pi, and Prime Agent session history on this machine or across Amir’s machines. Use for an AI Manager session ID, an earlier prompt, correction, decision, or tool call, including when the account or machine is unknown. Use AI Manager for launching, resuming, account usage, and live status."
metadata:
  short-description: "Find an agent session on Amir’s machines and read what happened"
---

# Agent History

Use history when the answer lives in what a session recorded. AI Manager may put two sessions for the same project under different accounts. The helper reads the native and managed history stores on the selected machine. It never needs a login or a pool change.

## Start where the evidence is

For Pod Base, `pd system-log` shows what the system did across sessions, such as when it queued a message, woke an agent or recorded pickup. See `pd skill system-log` to narrow the search. The session itself tells you what the agent saw, said or tried.

The helper is `scripts/agent_history.py` in this skill. Choose the shortest route from what the user already told you.

| What you know | Command after `python3 <this skill>/scripts/agent_history.py` |
| --- | --- |
| A session ID on this machine | `read <id>` |
| A session ID with an unknown machine | `locate <id>`, then run the printed `read` command |
| A machine or its nickname | `read <id> --machine studio` |
| A clue about Antigravity work on the Studio | `search --runtime agy --machine studio --since 7d "badge"` |
| A clue and no machine | `search --runtime agy --machine all --since 7d --limit 3 "badge"` |

Machine names, aliases, routes and eligibility come from the **machines** skill. Use the named machine directly. An unknown ID only needs a filename lookup across the fleet. Add `--runtime` when known. Each match names its machine, runtime, full ID, and source path. If more than one matches, use that evidence to select the copy or ask which session the user means. Report an unavailable machine when its history could change the answer.

These machines keep a week of chats. A Claude, Codex or Antigravity chat that nobody has used for a week is deleted at night, except the ones opened in a window on the M5. So when an older ID turns up nowhere, or a clue from weeks ago only finds M5 windows, say the chat is gone and look for what came of it in the project's own record.

## Read one session

- `read` and `locate` accept a full ID or its first eight or more characters. The normal lookup includes Claude account folders, Codex shared and account history, and native Antigravity account folders, including retained history. A user who supplies an ID need not know the account label.
- It prints where the session is (title, project, first and last activity,
  transcript path) and compact previews of its latest 40 entries in order:
  prompts, replies, tool calls (key arguments on stdout), tool results (middle
  trimmed on stdout), and compactions. The complete, untruncated session —
  including full tool-call payloads and full tool output — goes into
  `transcript.md` and `entries.jsonl` (whose paths it prints; pass `--full`
  to print untruncated entries to stdout too). Read `transcript.md` or
  `entries.jsonl` when you need the full story, such as the first time you
  review a session.
- To come back to the same session later, run the `next time:` command it
  printed (`read <id> --after <time>`). You see only what happened since.
- A session often continues earlier ones: a Claude transcript that opens with
  "This session is being continued from a previous conversation" starts with
  the agent's summary of the ask, not the ask. The header names each earlier
  session (`continues:`), back to where the work started. The user's real
  words are there.
- `read <id> --yours` prints previews of only what the user typed, across this
  session and every earlier one it continues, oldest first, and writes every
  message in full to `yours.md` and `entries.jsonl`. It is the cheap way to
  see what was actually asked, and to reread it.
  A scripted test session records its prompt as the user's too, and a test may
  open in a real person's voice, so look at the session's folder before you
  quote a line as theirs.
- The header also names the memory folders and instruction files
  (`memory:`, `instructions:`) that hold the user's standing rules for this
  work.
- A session's own id: Claude Code puts it in `$CLAUDE_CODE_SESSION_ID`,
  Codex in `$CODEX_THREAD_ID`. A fresh handoff can have a new ID. Read the original ID to inspect the earlier work. Link two sessions only when the recorded history identifies the predecessor.
- Remote result files live on the machine in the output. The printed `show`, pagination and next-read commands run from here and return to that machine.

Read the session itself before you judge it. A summary the session wrote, a
pane's last screen, or a search hit is a claim about the work; the entries
show what was done.

## Find sessions, prompts, or something said

```bash
python3 <this skill>/scripts/agent_history.py sessions --runtime <runtime>
python3 <this skill>/scripts/agent_history.py prompts  --runtime <runtime> --since today
python3 <this skill>/scripts/agent_history.py search   --runtime <runtime> wrong instead "read the"
python3 <this skill>/scripts/agent_history.py commands --runtime <runtime>
python3 <this skill>/scripts/agent_history.py goals    --runtime <runtime>
```

`--runtime` is one of `codex`, `claude`, `pi`, `prime`, `agy`. These commands
search the current project over the last 24 hours unless you widen them with
`--scope all-projects` or `--since 7d`; `search` takes words or `--regex`.
Each prints a few rows with their session ids and a `show:` command for one
row's detail. Hand a session id from a row to `read` to see the whole session
around it.

## Judgment

- **Scope.** Search the runtime you are running in unless the user names
  another or clearly means one ("prime", "agy", "the Antigravity reviewer").
  With no project named, use the current folder; with no time named, the
  last 24 hours; "today" is the local calendar day. Say what you assumed.
  If the current runtime is unclear, pick the one with recent activity for
  this project and say so.
- **Evidence.** Work out what would answer the question before choosing a
  command. "What prompt did I run" wants prompts; "where did I correct the
  agent" wants the user's turns and what came right before them; "what is it
  doing" or "is it on track" wants the session read in order. The playbook
  below has more of this when the ask is fuzzy.
- **Context before conclusions.** A row is a lead. Open the session or the
  hit's surroundings before calling something a correction, a mistake, or a
  decision.
- **Old words may be out of date.** When you read old chats to learn what
  someone wants, look at the date, then for anything newer they've said about
  it. So much changes in a couple of months that the old words may only show
  what they wanted then.
- **Your own parsing is a last resort.** Use it only for something the helper
  cannot show, and say what the helper could not do.
- **Limits and honesty.** Pi, Prime, and agy keep no goal store, so goals there come from
  transcript text only; agy results from a shortened `transcript.jsonl` (rather than
  `transcript_full.jsonl`) may carry truncated fields. State plainly how direct your
  evidence is: whether you read the exact stored text, inferred it from mutable state
  (such as Codex's `thread_goals`), read a compacted or truncated log, or searched
  specific stores and found nothing. Never present an inferred or partial trace as exact,
  or an incomplete search as a clean absence.
- **Privacy.** Quote short, relevant snippets unless the user asks for raw
  history.

## Answer

Lead with the answer. Give the assumed runtime, project, and time window when
the user did not. For each hit that matters, give the machine, runtime, time, session id,
project, transcript path, a short quote, and in plain English how direct the evidence is
(exact stored text, inferred from state, or from a compacted/partial trace). For no
match, say which stores were searched and how strong the absence is.

## References

- [references/helper-script.md](references/helper-script.md): every command,
  option, and output format. Read it when you need an option not shown here.
- [references/retrieval-playbook.md](references/retrieval-playbook.md): turning
  fuzzy asks ("where was I struggling") into evidence and search terms.
- [references/storage-map.md](references/storage-map.md): where each runtime
  keeps what, for questions the helper does not cover.
