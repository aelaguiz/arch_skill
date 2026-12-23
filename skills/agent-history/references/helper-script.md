# Agent History Helper Script

`scripts/agent_history.py` is a read-only helper for parsing Codex, Claude
Code, Pi, Prime Agent, and Antigravity CLI (agy) history stores. It exists because JSONL and SQLite
extraction is deterministic enough that agents should not reimplement it every
time.

The script is not a user-facing query language. The agent decides what the user
means, runs the helper with the current runtime and scope, inspects the
evidence, and writes the answer.

## Dependency Model

The helper is self-contained Python and uses only the standard library. It has
no runtime package dependencies. When `rg` is installed it finds the lines a
Claude or Codex search could use, so only those are decoded. A search by words
over a busy day costs seconds that way. `--regex` still decodes every line in the
time window, so search for a plain phrase from it first when one will do.

Run it from the skill's own folder:

```bash
python3 <this skill>/scripts/agent_history.py read <session id>
python3 <this skill>/scripts/agent_history.py <command> --runtime <codex|claude|pi|prime|agy>
```

If a future version needs non-stdlib dependencies, it must carry them in a PEP
723 script header and bootstrap through `uv --quiet run --script` so the host
agent does not have to figure out dependencies.

## Commands

- `locate <session id>` finds copies by filename across the managed fleet and prints a read command for each.
- `read <session id>`: open one session by its id, or the first 8 or more
  characters of it, and show what happened in it in order. See below.
- `sessions`: list candidate sessions for a runtime, cwd, and time window.
- `prompts`: extract submitted/user prompts.
- `commands`: extract slash/TUI command evidence.
- `goals`: extract goal evidence.
- `search`: search transcript, prompt, command, and tool text using
  agent-chosen terms or regex.
- `show`: show bounded detail for one result id from a prior run artifact.

## `read`

```text
OK agent-history read: <N> entries[ after <time>]; showing the last <M>; run=<run_dir>
session: <runtime> <full id>
title: <title or ->
project: <cwd>
activity: <first time> to <last time>
transcript: <path of the copy that was read>
older copies: <other paths>            (only when copies exist)
continues: <earlier id> <path>          (when the session continues another)
  which continues: <id> <path>          (back to the first session)
memory: <memory folders>                (Claude: those with anything in them)
instructions: <AGENTS.md / CLAUDE.md files for this project and user>
everything the user wrote, from the first session: python3 <script> read <id> --yours
readable copy: <run_dir>/transcript.md

<time> | <user|assistant|tool call|tool result|compaction|context> | <preview>
...

earlier entries: <run_dir>/transcript.md
next time: python3 <script> read <full id> --after <last time>
```

- The id is matched against transcript file and folder names, so the lookup
  does not read any transcript but the one it opens. With no `--runtime` it
  looks in every runtime; a prefix that matches several sessions prints them
  and exits 2; no match prints `NO_MATCH` with what was searched and exits 1.
- When AI Manager left copies of one session in several account folders, the
  most recently written copy is read and the others are listed.
- `context` entries are text the runtime injected rather than anyone typing
  it: Codex XML context/instruction envelopes, Claude meta messages and XML
  task/command notices. Claude `<system-reminder>` blocks are removed from
  user turns. Pi and Prime non-accounting `custom_message` entries appear
  labelled `custom:<customType>` and `agent_status` entries appear as
  `status`. Reasoning and thinking blocks are left out.
- `continues:` comes from the summary a continued Claude session opens with,
  which names the transcript it came from ("read the full transcript at:").
  Each earlier session is opened the same way, nearest first, back to the
  start (cycle-guarded). One that is no longer on this machine prints
  `(not on this machine: <path>)`.
- `--yours` prints only what the user typed, in this session and every
  earlier one it continues, oldest first, each line tagged with its session.
  Tool output, compaction summaries, runtime XML notifications, and injected
  context are left out, and a slash command prints as `/name args`. A message
  sent while a turn was running, which Claude stores as a queue entry rather
  than an ordinary message, is included at the time it arrived. On stdout it
  prints every message (`--last` still limits it), with up to 2,000 characters
  each (unless `--full` or `--max-preview-chars 0` is passed), and writes them
  untruncated to `yours.md` and `entries.jsonl`. Its `next time:` line keeps
  `--yours`.
- `memory:` lists Claude memory folders with anything in them, for the
  project folder and each folder above it, since Claude keys memory by the
  repo root. `instructions:` lists `AGENTS.md` and `CLAUDE.md` in those
  folders, plus the user's Claude or Codex instructions file.
- `--after <time>` keeps entries after that time, compared to the second.
  `--last <n>` sets how many entries print on stdout (default 40; `0` prints
  all). `--max-preview-chars <n>` sets each printed stdout line's length
  (default 300, or 2,000 for `--yours`; `0` disables stdout truncation).
  `--full` prints full untruncated entry text and full tool-call payloads to
  stdout as well.
- The run folder holds `transcript.md` (or `yours.md` with `--yours`: every
  matching entry, untruncated, with full tool-call payloads), `entries.jsonl`
  (untruncated, with full tool-call payloads), and `errors.jsonl`. Truncation
  and compact tool-argument previews apply to stdout only.
- `--claude-home`, `--codex-home`, `--agy-home`, `--prime-home`, `--pi-home`,
  and `--output-root` work as they do for the search commands.

## Machine selection

Use `--machine <id or alias>` on any command. Quote names with spaces. The helper reads the installed machines skill’s `references/machines.json`, takes its SSH route, and uses the installed history helper on that machine. `--machine local` works independently of the inventory. Ordinary commands default to local. `locate` defaults to all eligible machines. Use `--machine local` on `locate` to check only this host.

`--machine all` supports lookup and discovery commands. Each machine returns its own page (default 20 hits via `--limit`; pass a smaller `--limit` for an initial scan or a larger one when you need more hits per machine). Choose a specific machine for `read` or `show`. A project beneath the caller’s home maps to the same relative folder under the target user’s home. An absolute path outside the caller’s home is used literally. Use `--scope all-projects` when the project is unknown. Dates such as `today` use each selected machine’s clock.

In JSONL each remote hit carries `machine`, and a saved search hit also carries `run` for `show --machine <machine> --run <run> --id <row id>`. Full search artifacts and readable copies stay on the machine that holds the history. A complete ID lookup with no transcript exits 1. A partially searched fleet exits 3 and writes the missing machines to stderr. Matches from responding machines are still usable.

## AI Manager and native homes

- Claude uses `$CLAUDE_CONFIG_DIR`, `~/.claude`, and `~/.aimgr/claude-homes/<account>/.claude`.
- Codex uses `$CODEX_HOME`, `$CODEX_SQLITE_HOME`, `~/.codex`, `~/.aimgr/codex-cli`, and the native homes under `~/.aimgr/accounts/openai-codex/*/homes/*`. Shared history files, rollout directories and SQLite indexes are identified separately.
- Native Antigravity uses `~/.gemini/antigravity-cli` and `~/.aimgr/agy/<label>/home/.gemini/antigravity-cli`. Retired account folders named `.inactive-*` may still contain transcripts.

`--claude-home`, `--codex-home`, and `--agy-home` each select just the supplied runtime home on the target machine. The helper reads history without consulting provider credentials.

## Shared Options

- `--runtime codex|claude|pi|prime|agy`: required for all search commands. Use the
  current runtime by default. Optional for `read`.
- `--cwd <path>`: default is the process cwd.
- `--scope current-project|all-projects`: default is `current-project`.
- `--since <time>`: default is `24h`; accepts relative durations, ISO dates,
  ISO datetimes, and `today`.
- `--until <time>`: optional end time.
- `--include-sidechains`: include Claude subagent JSONL, Prime `sub-*` child
  transcripts, and agy subagent conversations.
- `--limit <n>`: default 20.
- `--max-results <n>`: default 2000 (`0` disables the cap). Bounds how many
  results are retained and written to disk; the newest are kept.
- `--page <n>`: default 1.
- `--format summary|jsonl`: default `summary`.
- `--max-preview-chars <n>`: default bounded preview.
- The machine writing the files picks its own managed scratch directory.
  These copies are temporary. Save anything you need to keep somewhere permanent.
  If that machine has no disk above reserve, the command still prints results
  and pagination, with a warning on stderr. There is no saved run to open with
  `show`. Standalone installations use the system temporary directory.
- `--output-root <path>` selects a directory on the writing machine. For a
  managed remote machine, use an existing directory in job scratch on its
  selected disk or omit the option and use the printed run path.
- `--codex-home`, `--claude-home`: read only that one home instead of every
  home (see Homes).
- `--pi-home` and `--prime-home` select alternate homes. `--agy-home` selects one Antigravity home.

`search` also accepts positional query terms and `--regex`.

## Runtime Notes

- `goals` has no store to read in `pi` and `prime`. The helper returns `/goal`
  command text when it exists and records the missing store in `sources.jsonl`.
- `sessions` for `pi` and `prime` reports session name, message count, model,
  AI Manager account label, compaction count, and the parent id for a child.
- Prime child transcripts are labelled from `rlm-subagents.jsonl`, so a child
  appears under its dispatch name rather than its directory id.
- Result kinds for these runtimes are `session`, `prompt`, `command`, `goal`,
  `message`, `agent_message`, `custom`, `status`, and `compaction`.
- `child_usage_attributed` records are never returned; they are accounting.
- `agy` reads each conversation's transcript and takes its title, project
  folder, and parent conversation from `conversation_summaries.db`. Prompts
  have agy's `<USER_REQUEST>` wrapper removed. `search` also matches the model's
  replies (`message`), its reasoning (`thinking`), tool calls including
  subagent briefs (`tool_call`), tool output (`tool_output`), and system
  messages (`system`). A subagent result names its parent conversation in
  `thread_id` and `context`.
- When the result cap bites, the summary line says `capped at <n>` and
  `sources.jsonl` records how many older sessions went unscanned.

## Output Contract

Default stdout is intentionally small:

```text
OK agent-history <command>: <N> matches; showing <M>; run=<run_dir>
<compact rows>
show: python3 <script> show --run <run_dir> --id <id> --context 3
next page: python3 <script> <command> ... --page <n>
```

No-match output:

```text
NO_MATCH agent-history <command>: searched <sources>; run=<run_dir>
```

Failure output:

```text
ERROR agent-history <command>: <reason>
```

Large data goes to disk, not stdout.

## Artifact Layout

Each run writes:

- `manifest.json`: runtime, command, cwd, scope, time range, source counts, and
  errors count.
- `results.jsonl`: one result per line, with untruncated `text` (`show --raw` prints it in full; default `show` bounds stdout with `--max-chars`).
- `sources.jsonl`: stores inspected.
- `errors.jsonl`: recoverable parse/read errors.

Result records include:

- `id`
- `runtime`
- `kind`
- `source`
- `confidence`
- `timestamp`
- `session_id` or `thread_id`
- `cwd`
- `path`
- `line` when available
- `role` when available
- `preview`
- `text_capped`
- `context`

## Script Discipline

- Default output must be bounded.
- Raw transcript text is drill-down, not default output.
- Bad JSONL lines should become recoverable errors, not aborts.
- Missing optional stores should be reported as absent sources, not fatal
  errors.
- The helper should expose evidence; the agent owns interpretation.
