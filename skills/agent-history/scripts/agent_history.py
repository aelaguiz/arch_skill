#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Read-only helpers for local Codex, Claude Code, Pi, Prime Agent, and
Antigravity CLI (agy) history.

The script prints bounded summaries for agents and writes complete result
artifacts to a run directory. It uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import datetime as dt
import functools
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile
import urllib.parse
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Callable, Iterable

import history_fleet


DEFAULT_LIMIT = 20
DEFAULT_PREVIEW_CHARS = 240
DEFAULT_TEXT_CHARS = 10000
# Keeps one broad query from writing a multi-hundred-MB results artifact. The
# newest results are kept; the summary says when the cap bit.
DEFAULT_MAX_RESULTS = 2000

# Pi and Prime Agent write the same `version: 3` session-event schema. Only the
# on-disk layout differs: Prime keeps flat `sessions/<uuid>.jsonl`, Pi keeps
# `sessions/--<encoded-cwd>--/<iso>_<uuid>.jsonl`. Extension debug and state
# files live beside Pi transcripts, so session files are matched by name and
# then confirmed by a `type: session` first line.
SESSION_UUID_NAME = re.compile(r"^[0-9a-fA-F-]{36}\.jsonl$")
PI_SESSION_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}T[0-9:.\-]+Z_[0-9a-fA-F-]{36}\.jsonl$")

# Token/cost accounting for child agents. High volume, never evidence.
SESSION_SKIP_TYPES = {"child_usage_attributed"}


class HistoryError(RuntimeError):
    pass


@dataclass
class TimeWindow:
    since: dt.datetime
    until: dt.datetime


@dataclass
class RunContext:
    command: str
    runtime: str | None
    cwd: Path
    scope: str
    window: TimeWindow | None
    output_root: Path | None
    codex_home: Path
    claude_home: Path
    pi_home: Path
    prime_home: Path
    limit: int
    page: int
    max_preview_chars: int
    fmt: str
    include_sidechains: bool
    max_results: int = DEFAULT_MAX_RESULTS
    run_dir: Path | None = None
    truncated: bool = False
    agy_home: Path | None = None
    # AI Manager keeps one Claude config folder per account and its own Codex
    # home, so a machine has many homes per runtime. Searches read all of them
    # unless a single home was passed explicitly.
    agy_homes: list[Path] = field(default_factory=list)
    claude_homes: list[Path] = field(default_factory=list)
    codex_homes: list[Path] = field(default_factory=list)
    # A search's words, for passing over transcript lines that cannot match.
    words: list[bytes] | None = None


@dataclass
class SessionCandidate:
    """One Pi/Prime transcript that survived the cwd and time-window prefilter."""

    path: Path
    header: dict[str, Any]
    source: str
    label: str = ""
    parent_session_id: str = ""


def eprint(message: str) -> None:
    print(message, file=sys.stderr)


def local_now() -> dt.datetime:
    return dt.datetime.now().astimezone()


def parse_time_value(raw: str | None, *, default: dt.datetime | None = None) -> dt.datetime:
    if raw is None or raw == "":
        if default is None:
            raise HistoryError("missing time value")
        return default

    value = raw.strip()
    now = local_now()
    lowered = value.lower()
    if lowered == "today":
        return now.replace(hour=0, minute=0, second=0, microsecond=0)

    rel = re.fullmatch(r"(\d+)([smhdw])", lowered)
    if rel:
        amount = int(rel.group(1))
        unit = rel.group(2)
        if unit == "s":
            delta = dt.timedelta(seconds=amount)
        elif unit == "m":
            delta = dt.timedelta(minutes=amount)
        elif unit == "h":
            delta = dt.timedelta(hours=amount)
        elif unit == "d":
            delta = dt.timedelta(days=amount)
        else:
            delta = dt.timedelta(weeks=amount)
        return now - delta

    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        parsed_date = dt.date.fromisoformat(value)
        return dt.datetime.combine(parsed_date, dt.time.min).astimezone()

    iso = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = dt.datetime.fromisoformat(iso)
    except ValueError as exc:
        raise HistoryError(f"could not parse time value {raw!r}") from exc
    if parsed.tzinfo is None:
        parsed = parsed.astimezone()
    return parsed.astimezone()


def parse_timestamp(raw: Any) -> dt.datetime | None:
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        value = float(raw)
        if value > 10_000_000_000:
            value = value / 1000.0
        try:
            return dt.datetime.fromtimestamp(value, tz=dt.timezone.utc).astimezone()
        except (OSError, OverflowError, ValueError):
            return None
    if isinstance(raw, str):
        text = raw.strip()
        if not text:
            return None
        if text.isdigit():
            return parse_timestamp(int(text))
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        try:
            parsed = dt.datetime.fromisoformat(text)
        except ValueError:
            return None
        try:
            if parsed.tzinfo is None:
                parsed = parsed.astimezone()
            return parsed.astimezone()
        except (OverflowError, OSError, ValueError):
            # agy stores an unset time as year 1, which local time cannot hold.
            return None
    return None


def iso_or_empty(value: dt.datetime | None) -> str:
    if value is None:
        return ""
    return value.astimezone().isoformat(timespec="seconds")


def in_window(timestamp: dt.datetime | None, window: TimeWindow | None) -> bool:
    if window is None or timestamp is None:
        return True
    return window.since <= timestamp <= window.until


def resolve_path(path: str | Path | None) -> Path | None:
    if not path:
        return None
    try:
        return Path(path).expanduser().resolve()
    except OSError:
        return Path(path).expanduser()


def same_project(record_cwd: str | None, target_cwd: Path, scope: str) -> bool:
    if scope == "all-projects":
        return True
    if not record_cwd:
        return True
    record_path = resolve_path(record_cwd)
    target_path = resolve_path(target_cwd)
    if record_path is None or target_path is None:
        return True
    if record_path == target_path:
        return True
    return record_path in target_path.parents or target_path in record_path.parents


def existing_unique_dirs(candidates: Iterable[str | Path | None], store: str) -> list[Path]:
    """Existing homes, counting two as one when their `store` folder is the same
    place (AI Manager's Codex home links its sessions back to ~/.codex)."""
    seen: set[Path] = set()
    homes: list[Path] = []
    for candidate in candidates:
        if not candidate:
            continue
        path = Path(candidate).expanduser()
        if not path.is_dir():
            continue
        key = resolve_path(path / store) or path
        if key in seen:
            continue
        seen.add(key)
        homes.append(path)
    return homes


def default_claude_homes() -> list[Path]:
    """This session's config folder, the default one, and every AI Manager account folder."""
    home = Path.home()
    accounts = sorted((home / ".aimgr" / "claude-homes").glob("*/.claude"))
    return existing_unique_dirs([os.environ.get("CLAUDE_CONFIG_DIR"), home / ".claude", *accounts], "projects")


def default_codex_homes() -> list[Path]:
    """AIM shares rollouts but can select a separate SQLite home or settings origin."""
    home = Path.home()
    accounts = sorted((home / ".aimgr/accounts/openai-codex").glob("*/homes/*"))
    candidates = [os.environ.get("CODEX_SQLITE_HOME"), os.environ.get("CODEX_HOME"),
                  home / ".codex", home / ".aimgr/codex-cli", *accounts]
    homes = existing_unique_dirs(candidates, ".")
    origins = [(path / "sessions").resolve().parent for path in homes if (path / "sessions").is_symlink()]
    return existing_unique_dirs([*homes, *origins], ".")


def agy_homes_from_args(args: argparse.Namespace) -> list[Path]:
    if args.agy_home:
        return [Path(args.agy_home).expanduser()]
    home = Path.home()
    native = Path(".gemini/antigravity-cli")
    accounts = sorted((home / ".aimgr/agy").glob("*/home"))
    # Retired accounts keep history. Other dot directories stage sign-in or repair.
    stores = [p / native for p in accounts if not p.parent.name.startswith(".") or p.parent.name.startswith(".inactive-")]
    return existing_unique_dirs([home / native, *stores], ".")


def machine_cluster() -> Path | None:
    # AI Manager can supply a private HOME. The disk policy belongs to the OS user.
    if os.name == "posix":
        import pwd

        try:
            cluster = Path(pwd.getpwuid(os.getuid()).pw_dir) / ".devcluster"
        except KeyError:
            return None
        if (cluster / "machine").is_file() or (cluster / "config/files/cleanup/job-space.py").is_file():
            return cluster
    return None


def export_root(explicit: Path | None) -> Path | None:
    """Allocate on the writer. A failed managed allocation must never spill into /tmp."""
    cluster = machine_cluster()
    if cluster is None or (explicit is not None and not history_fleet.worker_remote):
        root = explicit or Path(tempfile.gettempdir()) / "agent-history"
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        return root

    helper = cluster / "config/files/cleanup/job-space.py"
    job = Path("pod-work/agents/agent-history/runs")
    try:
        chosen = subprocess.run(
            [sys.executable, "-B", str(helper), "--scratch", str(job)],
            check=True, capture_output=True, text=True, timeout=20,
        )
        scratch = Path(chosen.stdout.strip())
        if not (scratch.is_absolute() and scratch.match(str(job / "scratch"))
                and scratch.is_dir() and scratch.resolve() == scratch):
            raise ValueError("invalid scratch directory")
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        reason = exc.stderr.strip() if isinstance(exc, subprocess.CalledProcessError) else str(exc)
        print(f"agent-history: results not saved ({reason})", file=sys.stderr)
        return None

    if explicit is None:
        return scratch
    # Only accept an existing scratch path on this receiver's chosen disk.
    jobs = scratch.parents[3]
    if explicit.is_relative_to(jobs) and explicit.is_dir() and explicit.resolve() == explicit:
        parts = explicit.relative_to(jobs).parts
        # Match the job boundary in machines, including the older Poker Skill layouts.
        company = int(parts[:1] in (("cratejoy",), ("pokerskill",)))
        index = company + 3
        if parts[:1] == ("pokerskill",) and len(parts) > 1 and parts[1].startswith("job-"):
            index = 3
        if parts[company:company + 1] != ("agents",) and parts[index - 1:index] == ("work",):
            index += 1
        if parts[index:index + 1] == ("scratch",) and explicit.stat().st_dev == scratch.stat().st_dev:
            return explicit
    raise HistoryError("use existing scratch on the receiving disk or omit --output-root")


def ensure_run_dir(ctx: RunContext) -> Path | None:
    if ctx.run_dir is not None:
        return ctx.run_dir
    root = export_root(ctx.output_root)
    if root is None:
        return None
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    slug_source = f"{ctx.command}-{ctx.runtime}-{ctx.cwd}"
    slug = hashlib.sha256(slug_source.encode("utf-8")).hexdigest()[:8]
    base = f"{stamp}-{ctx.command}-{slug}"
    attempt = 1
    while True:
        # Two identical queries in the same second would otherwise collide.
        run_dir = root / (base if attempt == 1 else f"{base}-{attempt}")
        try:
            run_dir.mkdir(mode=0o700)
            break
        except FileExistsError:
            attempt += 1
    ctx.run_dir = run_dir
    return run_dir


def read_jsonl(
    path: Path,
    errors: list[dict[str, Any]],
    wanted: Callable[[bytes], bool] | None = None,
    *,
    ends: int = 0,
    at: list[tuple[int, int]] | None = None,
) -> Iterable[tuple[int, dict[str, Any]]]:
    """Rows of a transcript. One can run to gigabytes, and decoding JSON is most of the cost of
    reading it, so `wanted` sees each raw line first and a line it refuses is never decoded.
    Lines within `ends` bytes of either end of the file are decoded whatever it says.
    `at` (from `lines_with`) names the only lines to read, by number and byte offset."""

    def lines(handle: Any) -> Iterable[tuple[int, bytes]]:
        for line_no, offset in at or []:
            handle.seek(offset)
            yield line_no, handle.readline()

    try:
        with path.open("rb") as handle:
            last = os.fstat(handle.fileno()).st_size - ends
            read = 0
            for line_no, raw in enumerate(handle, 1) if at is None else lines(handle):
                start, read = read, read + len(raw)
                if wanted is not None and not (ends and (start < ends or read > last)) and not wanted(raw):
                    continue
                line = raw.decode("utf-8", errors="replace")
                if not line.strip():
                    continue
                try:
                    value = json.loads(line)
                except json.JSONDecodeError as exc:
                    errors.append(
                        {
                            "path": str(path),
                            "line": line_no,
                            "error": f"invalid JSONL: {exc}",
                        }
                    )
                    continue
                if isinstance(value, dict):
                    yield line_no, value
    except FileNotFoundError:
        return
    except OSError as exc:
        errors.append({"path": str(path), "error": str(exc)})


# Structure is always written plainly, and the same characters inside someone's text are
# escaped (\"role\"), so these find a row's own fields and never words about them.
USER_ROLE = re.compile(rb'"role":\s*"user"')
USER_ROW = re.compile(rb'"type":\s*"user"')
TEXT_BLOCK = re.compile(rb'"type":\s*"text"')
TOOL_RESULT_BLOCK = re.compile(rb'"type":\s*"tool_result"')
CODEX_TIME = re.compile(rb'\{"timestamp":\s*"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.\d+)?Z"')


def claude_prompt_line(raw: bytes) -> bool:
    """Could this row hold words the user typed? Most user rows only carry a tool's output."""
    return bool(USER_ROW.search(raw)) and not (TOOL_RESULT_BLOCK.search(raw) and not TEXT_BLOCK.search(raw))


def claude_typed_line(raw: bytes) -> bool:
    """What `read --yours` and the link to an earlier session need: prompts, queued prompts, titles."""
    return b"absorbed_mid_turn" in raw or b"-title" in raw or claude_prompt_line(raw)


def codex_typed_line(raw: bytes) -> bool:
    return bool(USER_ROLE.search(raw))


def search_words(args: argparse.Namespace) -> list[bytes] | None:
    """For each search term, the longest run of plain words in it, which the raw line must
    contain however its punctuation is escaped. None when a term has no such run, or for
    --regex: then every line is decoded."""
    if args.regex:
        return None
    words = []
    for term in args.query or []:
        if term.strip():
            # A tool call is matched as "tool_use Bash {...}", and that join is ours, not the line's.
            run = r"[a-z0-9_]+" if "tool_use" in term.lower() else r"[a-z0-9_]+(?: [a-z0-9_]+)*"
            found = re.findall(run, term.lower())
            if not found:
                return None
            words.append(max(found, key=len).encode())
    return words


def lines_with(paths: list[Path], patterns: list[str] | None) -> dict[Path, list[tuple[int, int]]] | None:
    """Where these files match any pattern: line number and byte offset. ripgrep reads
    transcripts over ten times as cheaply as Python does. None means read every line here,
    which is also what happens when ripgrep is missing or could not read a file."""
    rg = shutil.which("rg", path=os.pathsep.join([os.environ.get("PATH", ""), "/opt/homebrew/bin", "/usr/local/bin"]))
    if patterns is None or rg is None:
        return None
    options = "--no-config --text --ignore-case --threads 2 --no-heading --with-filename --null --line-number --byte-offset --max-columns 1"
    command = [rg, *options.split(), *(part for pattern in patterns for part in ("-e", pattern)), "--"]
    found: dict[Path, list[tuple[int, int]]] = {path: [] for path in paths}
    for start in range(0, len(paths), 1000):
        done = subprocess.run([*command, *map(str, paths[start:start + 1000])], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if done.returncode not in (0, 1):
            return None
        for hit in done.stdout.splitlines():
            name, _, place = hit.partition(b"\0")
            line_no, offset, _ = place.split(b":", 2)
            found[Path(os.fsdecode(name))].append((int(line_no), int(offset)))
    return found


def line_patterns(ctx: RunContext, mode: str) -> list[str] | None:
    """What a line must contain for this search to use it, for `lines_with`; None when any line might do."""
    words = [word.decode() for word in ctx.words] if ctx.words else None
    if ctx.runtime == "claude":
        queued = ["queue-operation"]
        return {"prompts": [r'"type":\s*"user"'], "commands": queued, "goals": queued, "search": words}.get(mode)
    typed = [r'"role":\s*"user"']
    patterns = {"prompts": typed, "commands": typed, "goals": ["_goal"], "search": words}.get(mode)
    return patterns and [*patterns, "session_meta"]


def codex_line_in_window(window: TimeWindow | None) -> Callable[[bytes], bool] | None:
    """Codex puts the time first on each line, so one from another day can be passed over undecoded."""
    if window is None:
        return None
    since, until = (
        moment.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S").encode() for moment in (window.since, window.until)
    )

    def wanted(raw: bytes) -> bool:
        stamp = CODEX_TIME.match(raw)
        return stamp is None or since <= stamp[1] <= until or b"session_meta" in raw[:200]

    return wanted


def cap_text(text: str, max_chars: int = DEFAULT_TEXT_CHARS) -> tuple[str, bool]:
    if len(text) <= max_chars:
        return text, False
    return text[: max_chars - 20] + "\n[...truncated...]", True


def preview_text(text: str, max_chars: int) -> str:
    collapsed = re.sub(r"\s+", " ", text).strip()
    if len(collapsed) <= max_chars:
        return collapsed
    return collapsed[: max_chars - 3].rstrip() + "..."


def content_to_text(content: Any) -> str:
    parts: list[str] = []
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                block_type = block.get("type")
                if block_type in {"text", "thinking"} and isinstance(block.get(block_type), str):
                    parts.append(block[block_type])
                elif block_type == "tool_use":
                    name = block.get("name", "")
                    payload = block.get("input")
                    parts.append(f"tool_use {name} {json.dumps(payload, sort_keys=True, default=str)}")
                elif block_type == "tool_result":
                    parts.append(content_to_text(block.get("content")))
                elif isinstance(block.get("text"), str):
                    parts.append(block["text"])
    elif isinstance(content, dict):
        for key in ("text", "content", "thinking"):
            if isinstance(content.get(key), str):
                parts.append(content[key])
    return "\n".join(part for part in parts if part)


def recursively_collect_strings(value: Any, limit: int | None = None) -> list[str]:
    found: list[str] = []

    def walk(item: Any) -> None:
        if limit is not None and len(found) >= limit:
            return
        if isinstance(item, str):
            if item.strip():
                found.append(item)
        elif isinstance(item, dict):
            for child in item.values():
                walk(child)
        elif isinstance(item, list):
            for child in item:
                walk(child)

    walk(value)
    return found


def claude_user_prompt_text(content: Any) -> str:
    """Extract user-authored text from a Claude user message, ignoring tool_result blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text" and isinstance(block.get("text"), str):
                parts.append(block["text"])
        return "\n".join(part for part in parts if part)
    if isinstance(content, dict) and content.get("type") != "tool_result":
        for key in ("text", "content"):
            if isinstance(content.get(key), str):
                return content[key]
    return ""


def make_result(
    *,
    ctx: RunContext,
    kind: str,
    source: str,
    confidence: str,
    timestamp: dt.datetime | None,
    path: Path | None,
    text: str,
    session_id: str | None = None,
    thread_id: str | None = None,
    cwd: str | None = None,
    line: int | None = None,
    role: str | None = None,
    context: str | None = None,
) -> dict[str, Any]:
    return {
        "runtime": ctx.runtime,
        "kind": kind,
        "source": source,
        "confidence": confidence,
        "timestamp": iso_or_empty(timestamp),
        "session_id": session_id or "",
        "thread_id": thread_id or "",
        "cwd": cwd or "",
        "path": str(path) if path else "",
        "line": line,
        "role": role or "",
        "preview": preview_text(text, ctx.max_preview_chars),
        "text": text,
        "text_capped": False,
        "context": context or "",
    }


def sort_results(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    def key(item: dict[str, Any]) -> str:
        return item.get("timestamp") or ""

    return sorted(results, key=key, reverse=True)


def paginate(results: list[dict[str, Any]], limit: int, page: int) -> list[dict[str, Any]]:
    start = max(page - 1, 0) * limit
    return results[start : start + limit]


def write_artifacts(
    ctx: RunContext,
    results: list[dict[str, Any]],
    sources: list[dict[str, Any]],
    errors: list[dict[str, Any]],
) -> Path | None:
    for index, result in enumerate(results, 1):
        result["id"] = result.get("id") or f"r{index:04d}"
    run_dir = ensure_run_dir(ctx)
    if run_dir is None:
        return None
    manifest = {
        "command": ctx.command,
        "runtime": ctx.runtime,
        "cwd": str(ctx.cwd),
        "scope": ctx.scope,
        "since": iso_or_empty(ctx.window.since) if ctx.window else "",
        "until": iso_or_empty(ctx.window.until) if ctx.window else "",
        "result_count": len(results),
        "source_count": len(sources),
        "error_count": len(errors),
        "max_results": ctx.max_results,
        "truncated": ctx.truncated,
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    write_jsonl(run_dir / "results.jsonl", results)
    write_jsonl(run_dir / "sources.jsonl", sources)
    write_jsonl(run_dir / "errors.jsonl", errors)
    return run_dir


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")


def print_summary(
    ctx: RunContext,
    results: list[dict[str, Any]],
    visible: list[dict[str, Any]],
    sources: list[dict[str, Any]],
    run_dir: Path | None,
    extra_args: list[str],
) -> None:
    if ctx.fmt == "jsonl":
        for result in visible:
            if history_fleet.worker_machine:
                result = dict(result, machine=history_fleet.worker_machine)
                if run_dir is not None:
                    result["run"] = str(run_dir)
            print(json.dumps(result, sort_keys=True, ensure_ascii=False))
        return

    saved = f"; run={run_dir}" if run_dir else ""
    searched_names = list(dict.fromkeys(source.get("name", "unknown") for source in sources))
    searched = ",".join(searched_names) or "none"
    if len(sources) > len(searched_names):
        searched = f"{searched} ({len(sources)} stores)"
    if results:
        capped = (
            f" (capped at {ctx.max_results}; pass --max-results 0 for all, or narrow --since)" if ctx.truncated else ""
        )
        print(
            f"OK agent-history {ctx.command}: {len(results)} matches{capped}; "
            f"showing {len(visible)}{saved}"
        )
    else:
        homes = {"claude": ctx.claude_homes, "codex": ctx.codex_homes, "agy": ctx.agy_homes}.get(ctx.runtime or "", [])
        if homes:
            searched = f"{searched} in {len(homes)} {ctx.runtime} home{'s' if len(homes) != 1 else ''}"
        print(f"NO_MATCH agent-history {ctx.command}: searched {searched}{saved}")

    for result in visible:
        timestamp = result.get("timestamp") or "unknown-time"
        session = result.get("session_id") or result.get("thread_id") or "unknown-session"
        path = result.get("path") or "unknown-path"
        line = f":{result['line']}" if result.get("line") else ""
        print(
            f"{result['id']} | {timestamp} | {result.get('runtime')} | "
            f"{result.get('kind')} | {result.get('confidence')} | {session} | "
            f"{path}{line} | {result.get('preview')}"
        )

    if visible and run_dir is not None:
        first_id = visible[0]["id"]
        print(f"show: {history_fleet.followup('show')} --run {shlex.quote(str(run_dir))} --id {first_id} --context 3")
    if len(results) > ctx.page * ctx.limit:
        print(
            "next page: "
            f"{history_fleet.followup(ctx.command)} {shlex.join(extra_args)} --page {ctx.page + 1}"
        )


def sqlite_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    try:
        rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    except sqlite3.Error:
        return set()
    return {str(row[1]) for row in rows}


def codex_thread_rows(home: Path, errors: list[dict[str, Any]], *, text: bool) -> dict[str, dict[str, Any]]:
    """Every thread by ID. Titles and first messages hold gigabytes on a busy machine, so ask only to show them."""
    db = home / "state_5.sqlite"
    if not db.exists():
        return {}
    try:
        conn = sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)
    except sqlite3.Error as exc:
        errors.append({"path": str(db), "error": str(exc)})
        return {}
    try:
        cols = sqlite_columns(conn, "threads")
        if not cols:
            return {}
        wanted = [
            "id",
            "rollout_path",
            "cwd",
            "created_at",
            "updated_at",
            "created_at_ms",
            "updated_at_ms",
            *(("title", "first_user_message") if text else ()),
        ]
        selected = [col for col in wanted if col in cols]
        rows = conn.execute(f"SELECT {', '.join(selected)} FROM threads").fetchall()
        result: dict[str, dict[str, Any]] = {}
        for row in rows:
            item = dict(zip(selected, row))
            if item.get("id"):
                result[str(item["id"])] = item
        return result
    except sqlite3.Error as exc:
        errors.append({"path": str(db), "error": str(exc)})
        return {}
    finally:
        conn.close()


def codex_thread_timestamp(row: dict[str, Any]) -> dt.datetime | None:
    return (
        parse_timestamp(row.get("updated_at_ms"))
        or parse_timestamp(row.get("updated_at"))
        or parse_timestamp(row.get("created_at_ms"))
        or parse_timestamp(row.get("created_at"))
    )


def codex_rollout_paths(
    threads: dict[str, dict[str, Any]],
    ctx: RunContext,
) -> list[Path]:
    paths: set[Path] = set()
    if ctx.command != "sessions":
        for row in threads.values():
            if not row.get("rollout_path") or not in_window(codex_thread_timestamp(row), ctx.window):
                continue
            if same_project(row.get("cwd"), ctx.cwd, ctx.scope):
                path = Path(row["rollout_path"]).expanduser()
                if path.is_file():
                    paths.add(path.resolve())
    for store in ("sessions", "archived_sessions"):
        for root in codex_stores(ctx, store):
            for path in root.rglob("rollout-*.jsonl"):
                match = UUID_AT_END.search(path.name)
                if match and match[1] in threads:
                    if ctx.command == "sessions":
                        continue
                    row = threads[match[1]]
                    if not same_project(row.get("cwd"), ctx.cwd, ctx.scope):
                        continue
                if written_in_window(path, ctx.window):
                    paths.add(path)
    return sorted(paths)


def codex_stores(ctx: RunContext, name: str) -> list[Path]:
    return list(dict.fromkeys((home / name).resolve() for home in ctx.codex_homes if (home / name).exists()))


def written_in_window(path: Path, window: TimeWindow | None) -> bool:
    """A transcript last written before the window opened cannot hold a match."""
    if window is None:
        return True
    mtime = file_mtime(path)
    return mtime is None or mtime >= window.since


def collect_codex_sessions(ctx: RunContext, threads: dict, db: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    errors: list[dict[str, Any]] = []
    sources = [{"name": "codex_state", "path": str(db)}]
    results: list[dict[str, Any]] = []
    for thread_id, row in threads.items():
        ts = codex_thread_timestamp(row)
        if not in_window(ts, ctx.window) or not same_project(row.get("cwd"), ctx.cwd, ctx.scope):
            continue
        text = row.get("title") or row.get("first_user_message") or thread_id
        results.append(
            make_result(
                ctx=ctx,
                kind="session",
                source="codex_state.threads",
                confidence="exact",
                timestamp=ts,
                path=db,
                text=str(text),
                thread_id=thread_id,
                cwd=row.get("cwd"),
            )
        )
    return sort_results(results), sources, errors


def collect_codex_history_prompts(
    ctx: RunContext,
    path: Path,
    threads: dict[str, dict[str, Any]],
    errors: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    sources = [{"name": "codex_history", "path": str(path)}]
    results: list[dict[str, Any]] = []
    for line_no, row in read_jsonl(path, errors):
        thread_id = str(row.get("session_id") or row.get("conversation_id") or "")
        thread = threads.get(thread_id, {})
        ts = parse_timestamp(row.get("ts"))
        if not in_window(ts, ctx.window):
            continue
        if not same_project(thread.get("cwd"), ctx.cwd, ctx.scope):
            continue
        text = str(row.get("text") or "")
        if not text:
            continue
        results.append(
            make_result(
                ctx=ctx,
                kind="prompt",
                source="codex_history",
                confidence="exact",
                timestamp=ts,
                path=path,
                line=line_no,
                text=text,
                thread_id=thread_id,
                cwd=thread.get("cwd"),
                role="user",
            )
        )
    return results, sources


def extract_codex_rollout_records(
    ctx: RunContext,
    threads: dict[str, dict[str, Any]],
    errors: list[dict[str, Any]],
    *,
    mode: str,
    matcher: Any | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    paths = codex_rollout_paths(threads, ctx)
    sources = [{"name": "codex_rollouts", "path": str(path)} for path in paths]
    results: list[dict[str, Any]] = []
    wanted = codex_line_in_window(ctx.window)
    places = lines_with(paths, line_patterns(ctx, mode)) or {}
    for path in paths:
        thread_id = ""
        cwd = ""
        for line_no, row in read_jsonl(path, errors, wanted, at=places.get(path)):
            ts = parse_timestamp(row.get("timestamp"))
            row_type = row.get("type")
            payload = row.get("payload") if isinstance(row.get("payload"), dict) else {}
            if row_type == "session_meta":
                thread_id = str(payload.get("id") or thread_id)
                cwd = str(payload.get("cwd") or cwd)
                continue
            if not in_window(ts, ctx.window):
                continue
            if cwd and not same_project(cwd, ctx.cwd, ctx.scope):
                continue

            if row_type == "response_item":
                payload_type = payload.get("type")
                if payload_type == "message":
                    role = str(payload.get("role") or "")
                    text = content_to_text(payload.get("content"))
                    if mode == "prompts" and role == "user" and text:
                        results.append(
                            make_result(
                                ctx=ctx,
                                kind="prompt",
                                source="codex_rollout.message",
                                confidence="exact",
                                timestamp=ts,
                                path=path,
                                line=line_no,
                                text=text,
                                thread_id=thread_id,
                                cwd=cwd,
                                role=role,
                            )
                        )
                    elif mode == "commands" and role == "user" and text.strip().startswith("/"):
                        results.append(
                            make_result(
                                ctx=ctx,
                                kind="command",
                                source="codex_rollout.message",
                                confidence="exact",
                                timestamp=ts,
                                path=path,
                                line=line_no,
                                text=text,
                                thread_id=thread_id,
                                cwd=cwd,
                                role=role,
                            )
                        )
                    elif mode == "search" and text and matcher(text):
                        results.append(
                            make_result(
                                ctx=ctx,
                                kind="message",
                                source="codex_rollout.message",
                                confidence="exact",
                                timestamp=ts,
                                path=path,
                                line=line_no,
                                text=text,
                                thread_id=thread_id,
                                cwd=cwd,
                                role=role,
                            )
                        )
                elif payload_type == "function_call":
                    name = str(payload.get("name") or "")
                    args = payload.get("arguments")
                    text = f"{name} {args if isinstance(args, str) else json.dumps(args, sort_keys=True, default=str)}"
                    if mode == "goals" and name in {"create_goal", "update_goal"}:
                        results.append(
                            make_result(
                                ctx=ctx,
                                kind="goal",
                                source="codex_rollout.function_call",
                                confidence="exact",
                                timestamp=ts,
                                path=path,
                                line=line_no,
                                text=text,
                                thread_id=thread_id,
                                cwd=cwd,
                                role="tool_call",
                            )
                        )
                    elif mode == "search" and matcher(text):
                        results.append(
                            make_result(
                                ctx=ctx,
                                kind="tool_call",
                                source="codex_rollout.function_call",
                                confidence="exact",
                                timestamp=ts,
                                path=path,
                                line=line_no,
                                text=text,
                                thread_id=thread_id,
                                cwd=cwd,
                                role="tool_call",
                            )
                        )
            elif row_type == "event_msg" and mode == "search":
                text = "\n".join(recursively_collect_strings(payload))
                if text and matcher(text):
                    results.append(
                        make_result(
                            ctx=ctx,
                            kind="event",
                            source="codex_rollout.event_msg",
                            confidence="exact",
                            timestamp=ts,
                            path=path,
                            line=line_no,
                            text=text,
                            thread_id=thread_id,
                            cwd=cwd,
                        )
                    )
    return results, sources


def collect_codex_goals(ctx: RunContext, threads: dict, db: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    errors: list[dict[str, Any]] = []
    sources = [{"name": "codex_thread_goals", "path": str(db)}]
    results: list[dict[str, Any]] = []
    if db.exists():
        try:
            conn = sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)
            cols = sqlite_columns(conn, "thread_goals")
            if cols:
                selected = [col for col in ("thread_id", "goal_id", "objective", "status", "token_budget", "tokens_used", "time_used_seconds", "created_at_ms", "updated_at_ms") if col in cols]
                for row in conn.execute(f"SELECT {', '.join(selected)} FROM thread_goals").fetchall():
                    item = dict(zip(selected, row))
                    thread_id = str(item.get("thread_id") or "")
                    thread = threads.get(thread_id, {})
                    ts = parse_timestamp(item.get("updated_at_ms")) or parse_timestamp(item.get("created_at_ms"))
                    if not in_window(ts, ctx.window):
                        continue
                    if not same_project(thread.get("cwd"), ctx.cwd, ctx.scope):
                        continue
                    objective = str(item.get("objective") or "")
                    status = str(item.get("status") or "")
                    text = f"/goal current state: {objective} [{status}]"
                    results.append(
                        make_result(
                            ctx=ctx,
                            kind="goal",
                            source="codex_state.thread_goals",
                            confidence="inferred",
                            timestamp=ts,
                            path=db,
                            text=text,
                            thread_id=thread_id,
                            cwd=thread.get("cwd"),
                        )
                    )
            conn.close()
        except sqlite3.Error as exc:
            errors.append({"path": str(db), "error": str(exc)})
    return results, sources, errors


def collect_codex(ctx: RunContext, mode: str, matcher: Any | None = None) -> tuple[list, list, list]:
    results, sources, errors = [], [], []
    threads: dict[str, dict] = {}
    for db in codex_stores(ctx, "state_5.sqlite"):
        rows = codex_thread_rows(db.parent, errors, text=mode == "sessions")
        threads.update(rows)
        if mode in {"sessions", "commands", "goals"}:
            collect = collect_codex_sessions if mode == "sessions" else collect_codex_goals
            records, stores, problems = collect(ctx, rows, db)
            results.extend([dict(row, kind="command") for row in records] if mode == "commands" else records)
            sources.extend(stores)
            errors.extend(problems)
    if mode == "sessions":
        # A retained or newly written rollout can predate its index entry.
        for path in codex_rollout_paths(threads, ctx):
            match = UUID_AT_END.search(path.name)
            if not match or match[1] in threads:
                continue
            first = next(read_jsonl(path, errors), None)
            if not first or first[1].get("type") != "session_meta":
                continue
            meta = first[1].get("payload") or {}
            ts = file_mtime(path)
            if in_window(ts, ctx.window) and same_project(meta.get("cwd"), ctx.cwd, ctx.scope):
                results.append(make_result(ctx=ctx, kind="session", source="codex_rollout.session_meta",
                    confidence="exact", timestamp=ts, path=path, text=match[1], thread_id=match[1], cwd=meta.get("cwd")))
        sources.extend({"name": "codex_rollouts", "path": str(root)} for store in ("sessions", "archived_sessions")
                       for root in codex_stores(ctx, store))
        return dedupe_results(sort_results(results)), sources, errors
    if mode in {"prompts", "commands", "search"}:
        for history_path in codex_stores(ctx, "history.jsonl"):
            records, stores = collect_codex_history_prompts(ctx, history_path, threads, errors)
            sources.extend(stores)
            if mode == "commands":
                results.extend(dict(r, kind="command") for r in records if r["text"].lstrip().startswith("/"))
            elif mode == "search":
                results.extend(r for r in records if matcher(r["text"]))
            else:
                results.extend(records)
    records, stores = extract_codex_rollout_records(ctx, threads, errors, mode=mode, matcher=matcher)
    return sort_results(dedupe_results(results + records)), sources + stores, errors


def claude_project_files(home: Path, include_sidechains: bool) -> list[Path]:
    root = home / "projects"
    if not root.exists():
        return []
    files = sorted(root.glob("*/*.jsonl"))
    if include_sidechains:
        files.extend(sorted(root.glob("*/*/subagents/*.jsonl")))
    return files


def collect_claude_history(
    ctx: RunContext,
    errors: list[dict[str, Any]],
    *,
    mode: str,
    matcher: Any | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    path = ctx.claude_home / "history.jsonl"
    sources = [{"name": "claude_history", "path": str(path)}]
    results: list[dict[str, Any]] = []
    for line_no, row in read_jsonl(path, errors):
        ts = parse_timestamp(row.get("timestamp"))
        if not in_window(ts, ctx.window):
            continue
        project = str(row.get("project") or "")
        if not same_project(project, ctx.cwd, ctx.scope):
            continue
        text = str(row.get("display") or "")
        if not text:
            continue
        is_command = text.lstrip().startswith("/")
        if mode == "prompts" or (mode == "commands" and is_command) or (mode == "goals" and text.lstrip().startswith("/goal")) or (mode == "search" and matcher(text)):
            results.append(
                make_result(
                    ctx=ctx,
                    kind="command" if is_command and mode in {"commands", "goals"} else "prompt",
                    source="claude_history",
                    confidence="exact",
                    timestamp=ts,
                    path=path,
                    line=line_no,
                    text=text,
                    session_id=str(row.get("sessionId") or ""),
                    cwd=project,
                    role="user",
                )
            )
    return results, sources


def collect_claude_project_records(
    ctx: RunContext,
    errors: list[dict[str, Any]],
    *,
    mode: str,
    matcher: Any | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    files = [
        path
        for path in claude_project_files(ctx.claude_home, ctx.include_sidechains)
        if written_in_window(path, ctx.window)
    ]
    sources = [{"name": "claude_project_jsonl", "path": str(path)} for path in files]
    results: list[dict[str, Any]] = []
    sessions: dict[str, dict[str, Any]] = {}
    wanted = claude_prompt_line if mode == "prompts" else None
    places = lines_with(files, line_patterns(ctx, mode)) or {}
    for path in files:
        for line_no, row in read_jsonl(path, errors, wanted, at=places.get(path)):
            record_type = str(row.get("type") or "")
            session_id = str(row.get("sessionId") or "")
            cwd = str(row.get("cwd") or "")
            ts = parse_timestamp(row.get("timestamp"))
            if session_id:
                session = sessions.setdefault(
                    session_id,
                    {
                        "session_id": session_id,
                        "cwd": cwd,
                        "path": path,
                        "first_ts": ts,
                        "last_ts": ts,
                        "title": "",
                        "messages": 0,
                    },
                )
                if cwd and not session.get("cwd"):
                    session["cwd"] = cwd
                if ts and (session.get("first_ts") is None or ts < session["first_ts"]):
                    session["first_ts"] = ts
                if ts and (session.get("last_ts") is None or ts > session["last_ts"]):
                    session["last_ts"] = ts
                if record_type in {"user", "assistant"}:
                    session["messages"] += 1
                if record_type in {"custom-title", "ai-title"}:
                    session["title"] = row.get("customTitle") or row.get("aiTitle") or session.get("title") or ""

            if mode == "sessions":
                continue
            if not in_window(ts, ctx.window):
                continue
            if not same_project(cwd, ctx.cwd, ctx.scope):
                continue
            if record_type == "queue-operation":
                text = str(row.get("content") or "")
                if not text:
                    continue
                is_command = text.lstrip().startswith("/")
                if (mode == "commands" and is_command) or (mode == "goals" and text.lstrip().startswith("/goal")) or (mode == "search" and matcher(text)):
                    results.append(
                        make_result(
                            ctx=ctx,
                            kind="command",
                            source="claude_project.queue-operation",
                            confidence="exact",
                            timestamp=ts,
                            path=path,
                            line=line_no,
                            text=text,
                            session_id=session_id,
                            cwd=cwd,
                            role="user",
                        )
                    )
            elif record_type in {"user", "assistant"}:
                message = row.get("message") if isinstance(row.get("message"), dict) else {}
                role = str(message.get("role") or record_type)
                content = message.get("content")
                if mode == "prompts" and record_type == "user":
                    if row.get("isMeta") or row.get("isCompactSummary"):
                        continue
                    prompt_text = claude_user_prompt_text(content)
                    if prompt_text.strip():
                        results.append(
                            make_result(
                                ctx=ctx,
                                kind="prompt",
                                source="claude_project.user",
                                confidence="exact",
                                timestamp=ts,
                                path=path,
                                line=line_no,
                                text=prompt_text,
                                session_id=session_id,
                                cwd=cwd,
                                role=role,
                            )
                        )
                elif mode == "search":
                    text = content_to_text(content)
                    if text and matcher(text):
                        results.append(
                            make_result(
                                ctx=ctx,
                                kind="message",
                                source=f"claude_project.{record_type}",
                                confidence="exact",
                                timestamp=ts,
                                path=path,
                                line=line_no,
                                text=text,
                                session_id=session_id,
                                cwd=cwd,
                                role=role,
                            )
                        )

    if mode == "sessions":
        for session in sessions.values():
            ts = session.get("last_ts")
            if not in_window(ts, ctx.window):
                continue
            if not same_project(session.get("cwd"), ctx.cwd, ctx.scope):
                continue
            text = session.get("title") or f"{session['session_id']} ({session.get('messages', 0)} messages)"
            results.append(
                make_result(
                    ctx=ctx,
                    kind="session",
                    source="claude_project.session",
                    confidence="exact",
                    timestamp=ts,
                    path=session.get("path"),
                    text=str(text),
                    session_id=session["session_id"],
                    cwd=session.get("cwd"),
                )
            )
    return results, sources


def collect_claude(ctx: RunContext, mode: str, matcher: Any | None = None) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    errors: list[dict[str, Any]] = []
    results: list[dict[str, Any]] = []
    sources: list[dict[str, Any]] = []
    if mode in {"prompts", "commands", "goals", "search"}:
        history_results, history_sources = collect_claude_history(ctx, errors, mode=mode, matcher=matcher)
        results.extend(history_results)
        sources.extend(history_sources)
    project_results, project_sources = collect_claude_project_records(ctx, errors, mode=mode, matcher=matcher)
    results.extend(project_results)
    sources.extend(project_sources)
    return sort_results(results), sources, errors


def session_home(ctx: RunContext) -> Path:
    base = ctx.pi_home if ctx.runtime == "pi" else ctx.prime_home
    return base / "agent"


def session_message_text(content: Any, *, text_only: bool = False) -> str:
    """Flatten Pi/Prime message content blocks: text, thinking, toolCall, image."""
    if isinstance(content, str):
        return content
    parts: list[str] = []
    if not isinstance(content, list):
        return ""
    for block in content:
        if isinstance(block, str):
            parts.append(block)
            continue
        if not isinstance(block, dict):
            continue
        block_type = block.get("type")
        if block_type == "text" and isinstance(block.get("text"), str):
            parts.append(block["text"])
        elif text_only:
            continue
        elif block_type == "thinking" and isinstance(block.get("thinking"), str):
            parts.append(block["thinking"])
        elif block_type == "toolCall":
            name = str(block.get("name") or "")
            arguments = block.get("arguments")
            rendered = (
                arguments
                if isinstance(arguments, str)
                else json.dumps(arguments, sort_keys=True, default=str)
            )
            parts.append(f"toolCall {name} {rendered}")
        elif block_type == "image":
            parts.append("[image]")
        elif isinstance(block.get("text"), str):
            parts.append(block["text"])
    return "\n".join(part for part in parts if part)


def read_session_header(path: Path, errors: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Return the `type: session` first line, or None when this is not a transcript."""
    try:
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            first_line = handle.readline()
    except OSError as exc:
        errors.append({"path": str(path), "error": str(exc)})
        return None
    if not first_line.strip():
        return None
    try:
        header = json.loads(first_line)
    except json.JSONDecodeError:
        return None
    if not isinstance(header, dict) or header.get("type") != "session":
        return None
    return header


def file_mtime(path: Path) -> dt.datetime | None:
    try:
        return dt.datetime.fromtimestamp(path.stat().st_mtime).astimezone()
    except OSError:
        return None


def session_overlaps_window(header: dict[str, Any], path: Path, window: TimeWindow | None) -> bool:
    """A session spans [header timestamp, file mtime]; keep it when that overlaps."""
    if window is None:
        return True
    start = parse_timestamp(header.get("timestamp"))
    end = file_mtime(path)
    if start is not None and start > window.until:
        return False
    if end is not None and end < window.since:
        return False
    return True


def pi_session_files(home: Path) -> list[Path]:
    root = home / "sessions"
    if not root.exists():
        return []
    return sorted(path for path in root.glob("*/*.jsonl") if PI_SESSION_NAME.match(path.name))


def prime_session_files(home: Path) -> list[Path]:
    root = home / "sessions"
    if not root.exists():
        return []
    return sorted(path for path in root.glob("*.jsonl") if SESSION_UUID_NAME.match(path.name))


def prime_subagent_files(
    home: Path,
    root_session_id: str,
    errors: list[dict[str, Any]],
) -> list[tuple[Path, str]]:
    """Child transcripts for one Prime root, labelled from `rlm-subagents.jsonl`."""
    artifacts = home / "session-artifacts" / root_session_id
    if not artifacts.is_dir():
        return []
    labels: dict[str, str] = {}
    index = artifacts / "rlm-subagents.jsonl"
    if index.exists():
        for _, row in read_jsonl(index, errors):
            child_id = str(row.get("childId") or "")
            if child_id:
                labels[child_id] = str(row.get("sessionName") or child_id)
    found: list[tuple[Path, str]] = []
    for child_dir in sorted(artifacts.glob("sub-*")):
        for path in sorted(child_dir.glob("*.jsonl")):
            if SESSION_UUID_NAME.match(path.name):
                found.append((path, labels.get(child_dir.name, child_dir.name)))
    return found


def pi_prime_candidates(ctx: RunContext, errors: list[dict[str, Any]]) -> list[SessionCandidate]:
    home = session_home(ctx)
    files = pi_session_files(home) if ctx.runtime == "pi" else prime_session_files(home)
    candidates: list[SessionCandidate] = []
    for path in files:
        header = read_session_header(path, errors)
        if header is None:
            continue
        if not same_project(str(header.get("cwd") or ""), ctx.cwd, ctx.scope):
            continue
        if not session_overlaps_window(header, path, ctx.window):
            continue
        candidates.append(SessionCandidate(path=path, header=header, source=f"{ctx.runtime}_sessions"))

    if ctx.runtime != "prime" or not ctx.include_sidechains:
        return candidates

    children: list[SessionCandidate] = []
    for root in candidates:
        root_id = str(root.header.get("id") or "")
        if not root_id:
            continue
        for path, label in prime_subagent_files(home, root_id, errors):
            header = read_session_header(path, errors)
            if header is None:
                continue
            if not session_overlaps_window(header, path, ctx.window):
                continue
            children.append(
                SessionCandidate(
                    path=path,
                    header=header,
                    source="prime_subagents",
                    label=label,
                    parent_session_id=root_id,
                )
            )
    return candidates + children


def collect_pi_prime_records(
    ctx: RunContext,
    candidate: SessionCandidate,
    errors: list[dict[str, Any]],
    *,
    mode: str,
    matcher: Any | None = None,
    max_results: int | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    header = candidate.header
    session_id = str(header.get("id") or "")
    cwd = str(header.get("cwd") or "")
    path = candidate.path
    prefix = f"{ctx.runtime}_session"

    results: list[dict[str, Any]] = []
    name = candidate.label
    model = ""
    binding = ""
    messages = 0
    compactions = 0
    last_ts = parse_timestamp(header.get("timestamp"))

    def emit(**kwargs: Any) -> None:
        results.append(
            make_result(
                ctx=ctx,
                session_id=session_id,
                cwd=cwd,
                path=path,
                **kwargs,
            )
        )

    truncated = False
    for line_no, row in read_jsonl(path, errors):
        row_type = str(row.get("type") or "")
        if row_type in SESSION_SKIP_TYPES:
            continue
        ts = parse_timestamp(row.get("timestamp"))
        if ts is not None and (last_ts is None or ts > last_ts):
            last_ts = ts

        if row_type == "session_info":
            name = str(row.get("name") or name)
        elif row_type == "model_change":
            model = str(row.get("modelId") or model)
        elif row_type == "message":
            messages += 1
        elif row_type == "compaction":
            compactions += 1
        elif row_type == "custom" and row.get("customType") == "aimgr_credential_binding_v1":
            data = row.get("data") if isinstance(row.get("data"), dict) else {}
            binding = str(data.get("binding") or binding)

        if mode == "sessions" or not in_window(ts, ctx.window):
            continue

        if row_type == "message":
            message = row.get("message") if isinstance(row.get("message"), dict) else {}
            role = str(message.get("role") or "")
            if mode == "prompts":
                if role != "user":
                    continue
                text = session_message_text(message.get("content"), text_only=True)
                if not text.strip():
                    continue
                emit(
                    kind="prompt",
                    source=f"{prefix}.user",
                    confidence="exact",
                    timestamp=ts,
                    line=line_no,
                    text=text,
                    role=role,
                )
            elif mode in {"commands", "goals"}:
                if role != "user":
                    continue
                text = session_message_text(message.get("content"), text_only=True)
                if not text.strip().startswith("/goal" if mode == "goals" else "/"):
                    continue
                emit(
                    kind="goal" if mode == "goals" else "command",
                    source=f"{prefix}.user",
                    confidence="exact",
                    timestamp=ts,
                    line=line_no,
                    text=text,
                    role=role,
                )
            elif mode == "search":
                text = session_message_text(message.get("content"))
                if not text or not matcher(text):
                    continue
                emit(
                    kind="message",
                    source=f"{prefix}.{role or 'message'}",
                    confidence="exact",
                    timestamp=ts,
                    line=line_no,
                    text=text,
                    role=role,
                )
        elif row_type == "custom_message":
            custom_type = str(row.get("customType") or "")
            text = str(row.get("content") or "")
            if not text:
                continue
            if mode in {"commands", "goals"} and custom_type == "session_slash_command":
                details = row.get("details") if isinstance(row.get("details"), dict) else {}
                command = details.get("command") if isinstance(details.get("command"), dict) else {}
                command_text = str(command.get("text") or text)
                if mode == "goals" and not command_text.strip().startswith("/goal"):
                    continue
                emit(
                    kind="goal" if mode == "goals" else "command",
                    source=f"{prefix}.session_slash_command",
                    confidence="exact",
                    timestamp=ts,
                    line=line_no,
                    text=command_text,
                    role="user",
                )
            elif mode == "search" and matcher(text):
                emit(
                    kind="agent_message" if custom_type == "agent_message" else "custom",
                    source=f"{prefix}.{custom_type or 'custom_message'}",
                    confidence="exact",
                    timestamp=ts,
                    line=line_no,
                    text=text,
                )
        elif row_type == "compaction" and mode == "search":
            summary = str(row.get("summary") or "")
            if summary and matcher(summary):
                emit(
                    kind="compaction",
                    source=f"{prefix}.compaction",
                    confidence="best_effort",
                    timestamp=ts,
                    line=line_no,
                    text=summary,
                    context="compaction summary; the replaced turns are no longer in this transcript",
                )
        elif row_type == "agent_status" and mode == "search":
            status = row.get("status") if isinstance(row.get("status"), dict) else {}
            summary = str(status.get("summary") or "")
            if summary and matcher(summary):
                emit(
                    kind="status",
                    source=f"{prefix}.agent_status",
                    confidence="exact",
                    timestamp=ts,
                    line=line_no,
                    text=summary,
                )
        elif row_type == "custom" and mode == "search":
            text = "\n".join(recursively_collect_strings(row.get("data")))
            if text and matcher(text):
                emit(
                    kind="custom",
                    source=f"{prefix}.{row.get('customType') or 'custom'}",
                    confidence="exact",
                    timestamp=ts,
                    line=line_no,
                    text=text,
                )

    if mode == "sessions":
        detail = [f"{messages} messages"]
        if model:
            detail.append(model)
        if binding:
            detail.append(f"account {binding}")
        if compactions:
            detail.append(f"{compactions} compactions")
        if candidate.parent_session_id:
            detail.append(f"child of {candidate.parent_session_id}")
        emit(
            kind="session",
            source=f"{prefix}.session",
            confidence="exact",
            timestamp=last_ts,
            text=f"{name or session_id} ({', '.join(detail)})",
        )

    if max_results is not None and len(results) > max_results:
        # Keep the newest matches inside this session rather than stopping at the oldest lines.
        results.sort(key=lambda item: (item.get("timestamp") or "", item.get("line") or 0), reverse=True)
        results = results[:max_results]
        truncated = True

    stats: dict[str, Any] = {
        "session_id": session_id,
        "messages": messages,
        "compactions": compactions,
    }
    if candidate.label:
        stats["child"] = candidate.label
    if truncated:
        stats["truncated"] = True
    return results, stats


def collect_pi_prime(
    ctx: RunContext,
    mode: str,
    matcher: Any | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    errors: list[dict[str, Any]] = []
    home = session_home(ctx)
    store_root = home / "sessions"

    candidates = pi_prime_candidates(ctx, errors)
    if not candidates:
        return [], [{"name": f"{ctx.runtime}_sessions", "path": str(store_root)}], errors

    results: list[dict[str, Any]] = []
    sources: list[dict[str, Any]] = []
    if mode == "goals":
        # There is no durable goal store in either runtime; `/goal` command text
        # inside transcripts is the only evidence, so say that in the receipt.
        sources.append(
            {
                "name": f"{ctx.runtime}_sessions",
                "path": str(store_root),
                "note": "no goal store in this runtime; /goal command text only",
            }
        )
    # Most recently active session first, so a capped scan keeps the newest evidence.
    def recency(candidate: SessionCandidate) -> str:
        latest = file_mtime(candidate.path) or parse_timestamp(candidate.header.get("timestamp"))
        return iso_or_empty(latest)

    ordered = sorted(candidates, key=recency, reverse=True)
    remaining = max(ctx.max_results, 0) if ctx.max_results else None
    skipped = 0
    for candidate in ordered:
        if remaining is not None and remaining <= 0:
            ctx.truncated = True
            skipped += 1
            continue
        candidate_results, stats = collect_pi_prime_records(
            ctx,
            candidate,
            errors,
            mode=mode,
            matcher=matcher,
            max_results=remaining,
        )
        results.extend(candidate_results)
        sources.append({"name": candidate.source, "path": str(candidate.path), **stats})
        if stats.get("truncated"):
            ctx.truncated = True
        if remaining is not None:
            remaining -= len(candidate_results)
    if skipped:
        sources.append(
            {
                "name": f"{ctx.runtime}_sessions_unscanned",
                "path": str(store_root),
                "note": f"{skipped} older sessions not scanned after the result cap",
            }
        )
    return sort_results(results), sources, errors


# Antigravity CLI (agy) keeps one folder per conversation under
# `brain/<conversation-id>/`, with a readable step log at
# `.system_generated/logs/transcript_full.jsonl` (untruncated) or
# `transcript.jsonl` (long fields cut, listed in `truncated_fields`).
# `conversation_summaries.db` maps each conversation to its title, workspace
# folder, and parent conversation; subagents carry a parent id.
AGY_REQUEST_RE = re.compile(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", re.DOTALL)


def agy_home(ctx: RunContext) -> Path:
    return ctx.agy_home or (Path.home() / ".gemini" / "antigravity-cli")


def agy_workspace_path(raw: Any) -> str:
    try:
        uris = json.loads(raw) if isinstance(raw, str) and raw else []
    except json.JSONDecodeError:
        return ""
    for uri in uris if isinstance(uris, list) else []:
        if isinstance(uri, str) and uri.startswith("file://"):
            return urllib.parse.unquote(urllib.parse.urlparse(uri).path)
    return ""


def agy_conversations(home: Path, errors: list[dict[str, Any]], ident: str | None = None) -> dict[str, dict[str, Any]]:
    """Return conversation metadata keyed by id, from the summary database and
    prompt history, plus every conversation folder that has a transcript."""

    conversations: dict[str, dict[str, Any]] = {}
    db_path = home / "conversation_summaries.db"
    if db_path.exists():
        try:
            conn = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)
            try:
                cols = sqlite_columns(conn, "conversation_summaries")
                wanted = [
                    name
                    for name in (
                        "conversation_id",
                        "title",
                        "preview",
                        "workspace_uris",
                        "parent_conversation_id",
                        "last_modified_time",
                    )
                    if name in cols
                ]
                if "conversation_id" in wanted:
                    for row in conn.execute(
                        f"SELECT {', '.join(wanted)} FROM conversation_summaries" + (" WHERE conversation_id = ?" if ident else ""),
                        (ident,) if ident else (),
                    ).fetchall():
                        record = dict(zip(wanted, row))
                        cid = str(record.get("conversation_id") or "")
                        if not cid:
                            continue
                        conversations[cid] = {
                            "title": str(record.get("title") or record.get("preview") or ""),
                            "cwd": agy_workspace_path(record.get("workspace_uris")),
                            "parent": str(record.get("parent_conversation_id") or ""),
                            "last_ts": parse_timestamp(record.get("last_modified_time")),
                        }
            finally:
                conn.close()
        except sqlite3.Error as exc:
            errors.append({"path": str(db_path), "error": f"sqlite: {exc}"})

    need_history = not ident or not conversations.get(ident, {}).get("cwd")
    history = read_jsonl(home / "history.jsonl", errors) if need_history else ()
    for _, row in history:
        cid = str(row.get("conversationId") or "")
        if cid and (not ident or ident == cid) and row.get("workspace"):
            info = conversations.setdefault(cid, {"title": "", "cwd": "", "parent": "", "last_ts": None})
            if not info.get("cwd"):
                info["cwd"] = str(row["workspace"])

    brain = home / "brain"
    if brain.is_dir():
        for folder in ([brain / ident] if ident else brain.iterdir()):
            logs = folder / ".system_generated" / "logs"
            transcript = logs / "transcript_full.jsonl"
            if not transcript.exists():
                transcript = logs / "transcript.jsonl"
            if transcript.exists():
                info = conversations.setdefault(
                    folder.name, {"title": "", "cwd": "", "parent": "", "last_ts": None}
                )
                info["transcript"] = transcript
                if info.get("last_ts") is None:
                    info["last_ts"] = file_mtime(transcript)
    return conversations


def agy_user_text(content: str) -> str:
    match = AGY_REQUEST_RE.search(content)
    return match.group(1) if match else content


def agy_tool_call_text(call: dict[str, Any]) -> str:
    args = call.get("args") if isinstance(call.get("args"), dict) else {}
    parts = []
    for key, value in args.items():
        if key in {"toolAction", "toolSummary"}:
            continue
        if isinstance(value, str):
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                pass
        parts.append(f"{key}: {value if isinstance(value, str) else json.dumps(value)}")
    return f"{call.get('name') or 'tool'}\n" + "\n".join(parts)


def collect_agy(ctx: RunContext, mode: str, matcher: Any | None = None) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    home = agy_home(ctx)
    errors: list[dict[str, Any]] = []
    results: list[dict[str, Any]] = []
    sources: list[dict[str, Any]] = [{"name": "agy_conversation_summaries", "path": str(home / "conversation_summaries.db")}]
    for cid, info in agy_conversations(home, errors).items():
        parent = info.get("parent") or ""
        if parent and not ctx.include_sidechains:
            continue
        cwd = info.get("cwd") or ""
        if not same_project(cwd, ctx.cwd, ctx.scope):
            continue
        context = f"subagent of conversation {parent}" if parent else ""
        title = info.get("title") or ""
        if mode == "sessions":
            if not in_window(info.get("last_ts"), ctx.window):
                continue
            results.append(
                make_result(
                    ctx=ctx,
                    kind="session",
                    source="agy.subagent_session" if parent else "agy.session",
                    confidence="exact",
                    timestamp=info.get("last_ts"),
                    path=info.get("transcript"),
                    text=title or cid,
                    session_id=cid,
                    thread_id=parent,
                    cwd=cwd,
                    context=context,
                )
            )
            continue
        transcript = info.get("transcript")
        if transcript is None:
            continue
        last_ts = info.get("last_ts")
        if ctx.window and last_ts is not None and last_ts < ctx.window.since:
            continue
        sources.append({"name": "agy_transcript", "path": str(transcript)})
        for line_no, row in read_jsonl(transcript, errors):
            ts = parse_timestamp(row.get("created_at"))
            if not in_window(ts, ctx.window):
                continue
            step_type = str(row.get("type") or "")
            confidence = "best_effort" if row.get("truncated_fields") else "exact"
            content = row.get("content") if isinstance(row.get("content"), str) else ""

            def add(kind: str, source: str, text: str, role: str) -> None:
                results.append(
                    make_result(
                        ctx=ctx,
                        kind=kind,
                        source=source,
                        confidence=confidence,
                        timestamp=ts,
                        path=transcript,
                        line=line_no,
                        text=text,
                        session_id=cid,
                        thread_id=parent,
                        cwd=cwd,
                        role=role,
                        context=context,
                    )
                )

            if step_type == "USER_INPUT":
                text = agy_user_text(content)
                if not text:
                    continue
                stripped = text.lstrip()
                if mode == "prompts":
                    add("prompt", "agy.user", text, "user")
                elif mode in {"commands", "goals"}:
                    if stripped.startswith("/goal" if mode == "goals" else "/"):
                        add("goal" if mode == "goals" else "command", "agy.user", text, "user")
                elif mode == "search" and matcher(text):
                    add("message", "agy.user", text, "user")
                continue
            if mode != "search":
                continue
            if step_type == "PLANNER_RESPONSE":
                if content and matcher(content):
                    add("message", "agy.assistant", content, "assistant")
                thinking = row.get("thinking") if isinstance(row.get("thinking"), str) else ""
                if thinking and matcher(thinking):
                    add("thinking", "agy.thinking", thinking, "assistant")
                for call in row.get("tool_calls") or []:
                    if not isinstance(call, dict):
                        continue
                    text = agy_tool_call_text(call)
                    if matcher(text):
                        add("tool_call", f"agy.tool_call.{call.get('name') or 'tool'}", text, "assistant")
            elif content and matcher(content):
                kind = "system" if step_type == "SYSTEM_MESSAGE" else "tool_output"
                add(kind, f"agy.{step_type.lower() or 'step'}", content, "system" if kind == "system" else "tool")
    return sort_results(results), sources, errors


def build_matcher(args: argparse.Namespace) -> Any:
    terms = list(args.query or [])
    if args.regex:
        pattern = re.compile(args.regex, re.IGNORECASE | re.MULTILINE)
        return lambda text: bool(pattern.search(text or ""))
    lowered = [term.lower() for term in terms if term.strip()]
    if not lowered:
        raise HistoryError("search requires query terms or --regex")
    return lambda text: any(term in (text or "").lower() for term in lowered)


def dedupe_results(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Drop exact repeats, which appear when a transcript was copied between account homes."""
    seen: set[tuple[Any, ...]] = set()
    kept: list[dict[str, Any]] = []
    for result in results:
        key = (
            result.get("kind"),
            result.get("session_id") or result.get("thread_id"),
            result.get("timestamp"),
            result.get("text"),
        )
        if result["kind"] == "session" and key[1]:
            key = key[:2]
        if key not in seen:
            seen.add(key)
            kept.append(result)
    return kept


def collect_across_homes(
    ctx: RunContext,
    home_field: str,
    homes: list[Path],
    collector: Any,
    mode: str,
    matcher: Any | None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    results: list[dict[str, Any]] = []
    sources: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    for home in homes:
        home_results, home_sources, home_errors = collector(replace(ctx, **{home_field: home}), mode, matcher=matcher)
        results.extend(home_results)
        sources.extend(home_sources)
        errors.extend(home_errors)
    return dedupe_results(sort_results(results)), sources, errors


def execute_search_command(args: argparse.Namespace) -> int:
    ctx = context_from_args(args, command=args.command)
    matcher = build_matcher(args) if args.command == "search" else None
    ctx.words = search_words(args) if args.command == "search" else None
    if ctx.runtime == "codex":
        results, sources, errors = collect_codex(ctx, args.command, matcher)
    elif ctx.runtime == "claude":
        results, sources, errors = collect_across_homes(ctx, "claude_home", ctx.claude_homes, collect_claude, args.command, matcher)
    elif ctx.runtime in {"pi", "prime"}:
        results, sources, errors = collect_pi_prime(ctx, args.command, matcher=matcher)
    elif ctx.runtime == "agy":
        results, sources, errors = collect_across_homes(ctx, "agy_home", ctx.agy_homes, collect_agy, args.command, matcher)
    else:
        raise HistoryError("--runtime must be codex, claude, pi, prime, or agy")

    if ctx.max_results and len(results) > ctx.max_results:
        results = results[: ctx.max_results]
        ctx.truncated = True

    visible = paginate(results, ctx.limit, ctx.page)
    run_dir = write_artifacts(ctx, results, sources, errors)
    extra_args = rebuild_args_for_next_page(args)
    print_summary(ctx, results, visible, sources, run_dir, extra_args)
    return 0


def rebuild_args_for_next_page(args: argparse.Namespace) -> list[str]:
    pieces = ["--runtime", args.runtime, "--cwd", str(args.cwd), "--scope", args.scope, "--since", args.since]
    for flag, value, default in (
        ("--limit", args.limit, DEFAULT_LIMIT), ("--max-results", args.max_results, DEFAULT_MAX_RESULTS),
        ("--max-preview-chars", args.max_preview_chars, DEFAULT_PREVIEW_CHARS),
        ("--output-root", args.output_root, None),
    ):
        if value != default:
            pieces.extend([flag, str(value)])
    if args.until:
        pieces.extend(["--until", args.until])
    if args.include_sidechains:
        pieces.append("--include-sidechains")
    for flag, value in (("--codex-home", args.codex_home), ("--claude-home", args.claude_home)):
        if value:
            pieces.extend([flag, str(value)])
    for flag, value, default in (
        ("--pi-home", args.pi_home, Path.home() / ".pi"),
        ("--prime-home", args.prime_home, Path.home() / ".prime"),
        ("--agy-home", args.agy_home, None),
    ):
        if str(value) != str(default):
            pieces.extend([flag, str(value)])
    if args.command == "search":
        if args.regex:
            pieces.extend(["--regex", args.regex])
        pieces.extend(args.query or [])
    return pieces


def homes_from_args(args: argparse.Namespace) -> tuple[list[Path], list[Path]]:
    """An explicit home narrows the search to that folder; otherwise every known home is read."""
    claude = [Path(args.claude_home).expanduser()] if args.claude_home else default_claude_homes()
    codex = [Path(args.codex_home).expanduser()] if args.codex_home else default_codex_homes()
    return claude, codex


def context_from_args(args: argparse.Namespace, *, command: str) -> RunContext:
    now = local_now()
    since = parse_time_value(args.since, default=now - dt.timedelta(hours=24))
    until = parse_time_value(args.until, default=now)
    claude_homes, codex_homes = homes_from_args(args)
    return RunContext(
        command=command,
        runtime=args.runtime,
        cwd=Path(args.cwd).expanduser().resolve(),
        scope=args.scope,
        window=TimeWindow(since=since, until=until),
        output_root=Path(args.output_root).expanduser() if args.output_root else None,
        codex_home=codex_homes[0] if codex_homes else Path.home() / ".codex",
        claude_home=claude_homes[0] if claude_homes else Path.home() / ".claude",
        claude_homes=claude_homes,
        codex_homes=codex_homes,
        pi_home=Path(args.pi_home).expanduser(),
        prime_home=Path(args.prime_home).expanduser(),
        limit=args.limit,
        max_results=args.max_results,
        page=args.page,
        max_preview_chars=args.max_preview_chars,
        fmt=args.format,
        include_sidechains=args.include_sidechains,
        agy_homes=agy_homes_from_args(args),
    )


def cmd_show(args: argparse.Namespace) -> int:
    run_dir = Path(args.run).expanduser()
    results_path = run_dir / "results.jsonl"
    errors: list[dict[str, Any]] = []
    results = [row for _, row in read_jsonl(results_path, errors)]
    target_index = next((idx for idx, row in enumerate(results) if row.get("id") == args.id), None)
    target = results[target_index] if target_index is not None else None
    if target is None:
        print(f"ERROR agent-history show: result id {args.id!r} not found in {results_path}")
        return 2
    print(f"OK agent-history show: {args.id}; run={run_dir}")
    print(
        f"{target.get('timestamp') or 'unknown-time'} | {target.get('runtime')} | "
        f"{target.get('kind')} | {target.get('confidence')} | "
        f"{target.get('session_id') or target.get('thread_id')}"
    )
    print(f"path: {target.get('path')}{':' + str(target.get('line')) if target.get('line') else ''}")
    print(f"cwd: {target.get('cwd')}")
    text = target.get("text") or target.get("preview") or ""
    if not args.raw and len(text) > args.max_chars:
        text = text[: args.max_chars - 20] + "\n[...truncated...]"
    print("")
    print(text)
    if target.get("context"):
        print("")
        print("context:")
        print(target["context"])
    if args.context > 0 and target_index is not None:
        start = max(0, target_index - args.context)
        end = min(len(results), target_index + args.context + 1)
        nearby = [row for idx, row in enumerate(results[start:end], start) if idx != target_index]
        if nearby:
            print("")
            print("nearby results:")
            for row in nearby:
                print(
                    f"{row.get('id')} | {row.get('timestamp') or 'unknown-time'} | "
                    f"{row.get('kind')} | {row.get('preview')}"
                )
    return 0


# ---------------------------------------------------------------------------
# read: open one session by id and show what happened in it, in order.
# ---------------------------------------------------------------------------

READ_RUNTIMES = ("claude", "codex", "agy", "prime", "pi")
READ_DEFAULT_LAST = 40
READ_PREVIEW_CHARS = 300
UUID_AT_END = re.compile(r"([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})\.jsonl$")
SYSTEM_REMINDER_RE = re.compile(r"<system-reminder>.*?</system-reminder>", re.DOTALL)
CODEX_CONTEXT_XML_PREFIXES = (
    "<environment_context>",
    "<user_instructions>",
    "<INSTRUCTIONS>",
    "<permissions",
    "<skill>",
)
CODEX_AGENTS_WRAPPER_RE = re.compile(r"^# AGENTS\.md instructions[^\n]*\n+<INSTRUCTIONS>(?:\s|$)")
# Keys surfaced first on compact stdout preview lines for tool calls; disk
# artifacts (`entries.jsonl`, `transcript.md`) and `--full` keep every argument.
TOOL_INPUT_KEYS = ("command", "cmd", "file_path", "path", "pattern", "url", "query", "skill", "description", "prompt")


def is_codex_injected_context(text: str) -> bool:
    """Identify Codex-injected context envelopes by strict XML tags rather than plain prose prefixes."""
    stripped = text.strip()
    if stripped.startswith(CODEX_CONTEXT_XML_PREFIXES):
        return True
    return bool(CODEX_AGENTS_WRAPPER_RE.match(stripped) and stripped.endswith("</INSTRUCTIONS>"))


@dataclass
class SessionFile:
    runtime: str
    session_id: str
    path: Path


FULL_ID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")


@functools.lru_cache(maxsize=None)
def claude_project_folders(home: Path) -> list[str]:
    try:
        with os.scandir(home / "projects") as entries:
            return [entry.path for entry in entries if entry.is_dir()]
    except OSError:
        return []


def find_session_files(args: argparse.Namespace, ident: str, runtimes: Iterable[str]) -> tuple[list[SessionFile], list[str]]:
    """Find transcripts whose session id starts with `ident`, by file name only."""
    claude_homes, codex_homes = homes_from_args(args)
    found: list[SessionFile] = []
    searched: list[str] = []
    wanted = ident.lower()
    for runtime in runtimes:
        if runtime == "claude":
            searched.append(f"{len(claude_homes)} Claude homes")
            for home in claude_homes:
                if FULL_ID.fullmatch(wanted):
                    # One check by name in each project folder. Listing them costs several times
                    # as much, and a busy Mac has tens of thousands.
                    names = (os.path.join(folder, f"{ident}.jsonl") for folder in claude_project_folders(home))
                    paths = [Path(name) for name in names if os.path.exists(name)]
                else:
                    paths = list((home / "projects").glob(f"*/{ident}*.jsonl"))
                for path in paths:
                    found.append(SessionFile("claude", path.stem, path))
        elif runtime == "codex":
            searched.append(f"{len(codex_homes)} Codex homes")
            for store, pattern in (("sessions", "*/*/*/rollout-"), ("archived_sessions", "rollout-")):
                for home in existing_unique_dirs(codex_homes, store):
                    for path in (home / store).glob(f"{pattern}*{ident}*.jsonl"):
                        match = UUID_AT_END.search(path.name)
                        if match and match[1].lower().startswith(wanted):
                            found.append(SessionFile("codex", match[1], path))
        elif runtime == "agy":
            homes = agy_homes_from_args(args)
            searched.append(f"{len(homes)} Antigravity homes")
            for home in homes:
                for folder in (home / "brain").glob(f"{ident}*"):
                    logs = folder / ".system_generated" / "logs"
                    transcript = logs / "transcript_full.jsonl"
                    if not transcript.exists():
                        transcript = logs / "transcript.jsonl"
                    if transcript.exists():
                        found.append(SessionFile("agy", folder.name, transcript))
        elif runtime == "prime":
            searched.append("Prime")
            for path in (Path(args.prime_home).expanduser() / "agent" / "sessions").glob(f"{ident}*.jsonl"):
                if SESSION_UUID_NAME.match(path.name):
                    found.append(SessionFile("prime", path.stem, path))
        elif runtime == "pi":
            searched.append("Pi")
            for path in (Path(args.pi_home).expanduser() / "agent" / "sessions").glob(f"*/*_{ident}*.jsonl"):
                match = UUID_AT_END.search(path.name)
                if match and PI_SESSION_NAME.match(path.name):
                    found.append(SessionFile("pi", match.group(1), path))
    return found, searched


def tool_call_full_text(name: str, payload: Any) -> str:
    """Render a tool call with its complete argument payload intact."""
    if isinstance(payload, str):
        try:
            parsed = json.loads(payload)
        except json.JSONDecodeError:
            return f"{name}: {payload}"
        return f"{name}: {json.dumps(parsed, sort_keys=True, ensure_ascii=False, default=str)}"
    if isinstance(payload, (dict, list)):
        return f"{name}: {json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)}"
    return f"{name}: {payload}" if payload is not None else name


def tool_input_summary(name: str, payload: Any) -> str:
    """Compact one-line summary for stdout preview only."""
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except json.JSONDecodeError:
            return f"{name}: {payload}"
    if isinstance(payload, dict):
        picked = [str(payload[key]) for key in TOOL_INPUT_KEYS if isinstance(payload.get(key), (str, list)) and payload.get(key)]
        if picked:
            return f"{name}: " + " | ".join(" ".join(p) if isinstance(p, list) else p for p in picked)
        return f"{name}: {json.dumps(payload, sort_keys=True, default=str)}"
    return f"{name}: {payload}" if payload is not None else name


class EntryLog:
    def __init__(self) -> None:
        self.entries: list[dict[str, Any]] = []
        self.meta: dict[str, Any] = {"cwd": "", "title": ""}

    def add(
        self,
        ts: dt.datetime | None,
        role: str,
        text: str,
        line: int | None,
        *,
        preview: str | None = None,
    ) -> None:
        text = (text or "").strip()
        if text:
            entry: dict[str, Any] = {"ts": ts, "role": role, "text": text, "line": line}
            if preview:
                entry["preview"] = preview.strip()
            self.entries.append(entry)

    def note_cwd(self, cwd: Any) -> None:
        if cwd and not self.meta["cwd"]:
            self.meta["cwd"] = str(cwd)


# Enough of a transcript's two ends to say when the session began and was last active.
SESSION_ENDS = 1_000_000


def claude_entries(path: Path, errors: list[dict[str, Any]], *, typed_only: bool = False) -> EntryLog:
    log = EntryLog()
    for line_no, row in read_jsonl(path, errors, claude_typed_line if typed_only else None, ends=SESSION_ENDS):
        record_type = str(row.get("type") or "")
        ts = parse_timestamp(row.get("timestamp"))
        log.note_cwd(row.get("cwd"))
        if record_type in {"custom-title", "ai-title"}:
            log.meta["title"] = row.get("customTitle") or row.get("aiTitle") or log.meta["title"]
            continue
        if record_type == "system" and row.get("subtype") == "compact_boundary":
            log.add(ts, "compaction", "context compacted", line_no)
            continue
        # A message the user sends while a turn is running is queued, then absorbed
        # into that turn; it never becomes an ordinary user row.
        if record_type == "queue-operation":
            if row.get("operation") == "remove" and row.get("reason") == "absorbed_mid_turn":
                text = str(row.get("content") or "")
                log.add(ts, "context" if is_claude_non_typed(text) else "user", text, line_no)
            continue
        if record_type not in {"user", "assistant"}:
            continue
        message = row.get("message") if isinstance(row.get("message"), dict) else {}
        content = message.get("content")
        if row.get("isCompactSummary"):
            log.add(ts, "compaction", content_to_text(content), line_no)
            continue
        speaker = "user" if record_type == "user" else "assistant"
        if row.get("isMeta"):
            speaker = "context"
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content
        for block in blocks if isinstance(blocks, list) else []:
            if not isinstance(block, dict):
                continue
            block_type = block.get("type")
            if block_type == "text":
                text = str(block.get("text") or "")
                if speaker == "user":
                    text = SYSTEM_REMINDER_RE.sub("", text)
                log.add(ts, speaker, text, line_no)
            elif block_type == "tool_use":
                name = str(block.get("name") or "tool")
                inp = block.get("input")
                log.add(
                    ts,
                    "tool call",
                    tool_call_full_text(name, inp),
                    line_no,
                    preview=tool_input_summary(name, inp),
                )
            elif block_type == "tool_result":
                text = content_to_text(block.get("content"))
                log.add(ts, "tool result", f"error: {text}" if block.get("is_error") else text, line_no)
    return log


def codex_output_text(output: Any) -> str:
    if isinstance(output, str):
        try:
            parsed = json.loads(output)
        except json.JSONDecodeError:
            return output
        if isinstance(parsed, dict) and isinstance(parsed.get("output"), str):
            return parsed["output"]
        return output
    if isinstance(output, dict):
        return str(output.get("output") or output.get("content") or json.dumps(output, default=str))
    return content_to_text(output)


def codex_entries(path: Path, errors: list[dict[str, Any]], *, typed_only: bool = False) -> EntryLog:
    log = EntryLog()
    for line_no, row in read_jsonl(path, errors, codex_typed_line if typed_only else None, ends=SESSION_ENDS):
        ts = parse_timestamp(row.get("timestamp"))
        row_type = row.get("type")
        payload = row.get("payload") if isinstance(row.get("payload"), dict) else {}
        if row_type == "session_meta":
            log.note_cwd(payload.get("cwd"))
            continue
        if row_type == "compacted":
            log.add(ts, "compaction", str(payload.get("message") or "context compacted"), line_no)
            continue
        if row_type != "response_item":
            continue
        payload_type = payload.get("type")
        if payload_type == "message":
            role = str(payload.get("role") or "")
            text = content_to_text(payload.get("content"))
            if role == "user":
                log.add(ts, "context" if is_codex_injected_context(text) else "user", text, line_no)
            elif role == "assistant":
                log.add(ts, "assistant", text, line_no)
            else:
                log.add(ts, "context", text, line_no)
        elif payload_type in {"function_call", "custom_tool_call"}:
            name = str(payload.get("name") or "tool")
            raw_args = payload.get("arguments", payload.get("input"))
            log.add(
                ts,
                "tool call",
                tool_call_full_text(name, raw_args),
                line_no,
                preview=tool_input_summary(name, raw_args),
            )
        elif payload_type == "local_shell_call":
            action = payload.get("action") if isinstance(payload.get("action"), dict) else {}
            log.add(
                ts,
                "tool call",
                tool_call_full_text("shell", action),
                line_no,
                preview=tool_input_summary("shell", action),
            )
        elif payload_type in {"function_call_output", "custom_tool_call_output", "local_shell_call_output"}:
            log.add(ts, "tool result", codex_output_text(payload.get("output")), line_no)
        elif payload_type == "web_search_call":
            action = payload.get("action")
            log.add(
                ts,
                "tool call",
                tool_call_full_text("web_search", action),
                line_no,
                preview=tool_input_summary("web_search", action),
            )
    return log


def agy_entries(path: Path, errors: list[dict[str, Any]]) -> EntryLog:
    log = EntryLog()
    for line_no, step in read_jsonl(path, errors):
        ts = parse_timestamp(step.get("created_at"))
        step_type = str(step.get("type") or "")
        content = str(step.get("content") or "")
        if step_type == "USER_INPUT":
            log.add(ts, "user", agy_user_text(content), line_no)
        elif step_type == "PLANNER_RESPONSE":
            log.add(ts, "assistant", content, line_no)
            for call in step.get("tool_calls") or []:
                if isinstance(call, dict):
                    log.add(ts, "tool call", agy_tool_call_text(call).replace("\n", " | "), line_no)
        elif step_type == "GENERIC":
            log.add(ts, "tool result", content, line_no)
        elif step_type == "SYSTEM_MESSAGE":
            log.add(ts, "context", content, line_no)
    return log


def pi_prime_entries(path: Path, errors: list[dict[str, Any]]) -> EntryLog:
    log = EntryLog()
    for line_no, row in read_jsonl(path, errors):
        row_type = str(row.get("type") or "")
        if row_type in SESSION_SKIP_TYPES:
            continue
        ts = parse_timestamp(row.get("timestamp"))
        if row_type == "session":
            log.note_cwd(row.get("cwd"))
        elif row_type == "session_info":
            log.meta["title"] = str(row.get("name") or log.meta["title"])
        elif row_type == "compaction":
            log.add(ts, "compaction", str(row.get("summary") or "context compacted"), line_no)
        elif row_type == "message":
            message = row.get("message") if isinstance(row.get("message"), dict) else {}
            role = str(message.get("role") or "")
            content = message.get("content")
            if role in {"toolResult", "tool"}:
                log.add(ts, "tool result", session_message_text(content), line_no)
                continue
            log.add(ts, "user" if role == "user" else "assistant", session_message_text(content, text_only=True), line_no)
            for block in content if isinstance(content, list) else []:
                if isinstance(block, dict) and block.get("type") == "toolCall":
                    name = str(block.get("name") or "tool")
                    args = block.get("arguments")
                    log.add(
                        ts,
                        "tool call",
                        tool_call_full_text(name, args),
                        line_no,
                        preview=tool_input_summary(name, args),
                    )
        elif row_type == "custom_message":
            custom_type = str(row.get("customType") or "custom_message")
            if custom_type in SESSION_SKIP_TYPES:
                continue
            details = row.get("details") if isinstance(row.get("details"), dict) else {}
            if custom_type == "session_slash_command":
                command = details.get("command") if isinstance(details.get("command"), dict) else {}
                text = str(command.get("text") or session_message_text(row.get("content")))
            else:
                text = session_message_text(row.get("content"))
                if not text and details:
                    text = json.dumps(details, sort_keys=True, ensure_ascii=False, default=str)
            log.add(ts, f"custom:{custom_type}", text, line_no)
        elif row_type == "agent_status":
            status = row.get("status") if isinstance(row.get("status"), dict) else {}
            task_state = str(status.get("taskState") or "")
            summary = str(status.get("summary") or "")
            parts = [part for part in (task_state, summary) if part]
            if parts:
                log.add(ts, "status", " | ".join(parts), line_no)
    return log


READ_PARSERS = {
    "claude": claude_entries,
    "codex": codex_entries,
    "agy": agy_entries,
    "prime": pi_prime_entries,
    "pi": pi_prime_entries,
}


def cap_keeping_ends(text: str, max_chars: int) -> str:
    """Cut the middle of long output: tool results end with what matters most
    (a test summary, an exit status, the error)."""
    if len(text) <= max_chars:
        return text
    head = max_chars * 2 // 3
    tail = max_chars - head
    return f"{text[:head]}\n[... {len(text) - max_chars} characters cut ...]\n{text[-tail:]}"


def file_newest_first(files: list[SessionFile]) -> list[SessionFile]:
    return sorted(files, key=lambda item: (file_mtime(item.path) or dt.datetime.min.replace(tzinfo=dt.timezone.utc)), reverse=True)


# A continued Claude session opens with a summary that names the transcript it
# came from: "... read the full transcript at: /path/<id>.jsonl".
FULL_TRANSCRIPT_RE = re.compile(r"full transcript at:\s*`?(\S+?\.jsonl)`?")
CLAUDE_NON_TYPED_XML_PREFIXES = ("<task-notification", "<local-command")
CLAUDE_INTERRUPTED_SENTINELS = {
    "[Request interrupted by user]",
    "[Request interrupted by user for tool use]",
}
COMMAND_RE = re.compile(r"<command-name>\s*(\S+?)\s*</command-name>(?:.*?<command-args>(.*?)</command-args>)?", re.S)


def is_claude_non_typed(text: str) -> bool:
    """Identify runtime-injected Claude notices by strict XML tags or exact interrupt sentinels."""
    stripped = text.strip()
    return stripped.startswith(CLAUDE_NON_TYPED_XML_PREFIXES) or stripped in CLAUDE_INTERRUPTED_SENTINELS


def earlier_transcript(log: EntryLog, session_id: str) -> Path | None:
    for entry in log.entries:
        if entry["role"] != "compaction":
            continue
        for match in FULL_TRANSCRIPT_RE.finditer(entry["text"]):
            named = Path(match.group(1))
            if session_id not in named.name:
                return named
    return None


def session_chain(args: argparse.Namespace, runtime: str, session_id: str, log: EntryLog) -> list[dict[str, Any]]:
    """The earlier sessions this one continues, nearest first, back to where the work started."""
    chain: list[dict[str, Any]] = []
    seen = {session_id}
    current_log, current_id = log, session_id
    while runtime == "claude":
        named = earlier_transcript(current_log, current_id)
        if named is None:
            break
        match = UUID_AT_END.search(named.name)
        earlier_id = match.group(1) if match else named.stem
        if earlier_id in seen:
            break
        seen.add(earlier_id)
        path: Path | None = named if named.exists() else None
        if path is None:
            found, _ = find_session_files(args, earlier_id, ["claude"])
            path = file_newest_first(found)[0].path if found else None
        item: dict[str, Any] = {"id": earlier_id, "path": path, "named": named, "log": None}
        chain.append(item)
        if path is None:
            break
        item["log"] = claude_entries(path, [], typed_only=True)
        current_log, current_id = item["log"], earlier_id
    return chain


def standing_rule_places(args: argparse.Namespace, runtime: str, path: Path, cwd: str) -> tuple[list[str], list[str]]:
    """Memory folders and instruction files that hold the user's standing rules for this session."""
    memory: list[Path] = []
    files: list[Path] = []
    # The project folder and the folders above it, up to the home folder: Claude
    # keys memory by the repo root, and instruction files stack up the tree.
    folders: list[Path] = []
    if cwd:
        here = Path(cwd)
        for folder in [here, *here.parents]:
            if folder == Path.home() or folder == folder.parent:
                break
            folders.append(folder)
    if runtime == "claude":
        claude_homes, _ = homes_from_args(args)
        slugs = [path.parent.name] + [re.sub(r"[^A-Za-z0-9]", "-", str(folder)) for folder in folders]
        memory = [home / "projects" / slug / "memory" for slug in dict.fromkeys(slugs) for home in claude_homes]
        files = [path.parent.parent.parent / "CLAUDE.md", Path.home() / ".claude" / "CLAUDE.md"]
    elif runtime == "codex":
        _, codex_homes = homes_from_args(args)
        files = [home / "AGENTS.md" for home in codex_homes]
    for folder in folders:
        files += [folder / "AGENTS.md", folder / "CLAUDE.md"]

    def existing(paths: list[Path], is_dir: bool) -> list[str]:
        out, seen = [], set()
        for item in paths:
            ok = (item.is_dir() and any(item.iterdir())) if is_dir else item.is_file()
            key = str(item.resolve()) if ok else ""
            if ok and key not in seen:
                seen.add(key)
                out.append(str(item))
        return out

    return existing(memory, True), existing(files, False)


def typed_messages(sources: list[tuple[str, EntryLog]]) -> list[dict[str, Any]]:
    """What the user typed, oldest session first: no tool output, summaries or notifications."""
    out: list[dict[str, Any]] = []
    for sid, log in sources:
        for entry in log.entries:
            if entry["role"] != "user":
                continue
            text = entry["text"].strip()
            if is_claude_non_typed(text):
                continue
            command = COMMAND_RE.search(text) if text.startswith("<command-") else None
            if command:
                text = f"{command.group(1)} {(command.group(2) or '').strip()}".strip()
            out.append(dict(entry, text=text, session=sid))
    return out


def session_matches(args: argparse.Namespace) -> tuple[str, list[SessionFile], list[str]]:
    ident = args.session.strip()
    if len(ident) < 8 or not re.fullmatch(r"[0-9A-Za-z-]+", ident):
        raise HistoryError("give the session id, or at least its first 8 characters")
    if re.fullmatch(r"[0-9a-fA-F-]+", ident):
        ident = ident.lower()
    found, searched = find_session_files(args, ident, [args.runtime] if args.runtime else READ_RUNTIMES)
    return ident, found, searched


def cmd_locate(args: argparse.Namespace) -> int:
    ident, found, searched = session_matches(args)
    machine = history_fleet.worker_machine or "local"
    unique = {(item.runtime, item.session_id, item.path.resolve()): item for item in found}
    for item in unique.values():
        if args.format == "jsonl":
            print(json.dumps(dict(machine=machine, runtime=item.runtime, session_id=item.session_id, path=str(item.path))))
        else:
            print(f"{machine} | {item.runtime} | {item.session_id} | {item.path}")
            print(f"read: {read_command(args, item.runtime, item.session_id, pin_runtime=True)}")
    if not found and args.format != "jsonl":
        print(f"NO_MATCH {ident} on {machine} ({', '.join(searched)})")
    return 0 if found else 1


def read_command(args: argparse.Namespace, runtime: str, ident: str, *, pin_runtime: bool = False) -> str:
    parts = [ident]
    if pin_runtime or args.runtime:
        parts.extend(["--runtime", runtime])
    home = getattr(args, runtime + "_home", None)
    if home and (runtime not in {"pi", "prime"} or Path(home) != Path.home() / ("." + runtime)):
        parts.extend(["--" + runtime + "-home", str(home)])
    return history_fleet.followup("read") + " " + shlex.join(parts)


def cmd_read(args: argparse.Namespace) -> int:
    ident, found, searched = session_matches(args)
    by_id: dict[tuple[str, str], list[SessionFile]] = {}
    for item in found:
        by_id.setdefault((item.runtime, item.session_id), []).append(item)

    if not by_id:
        print(f"NO_MATCH agent-history read: no session id starting {ident} in {', '.join(searched)} on this machine")
        if not history_fleet.worker_machine:
            print(f"find its machine: {history_fleet.followup('locate')} {ident}")
        return 1
    if len(by_id) > 1:
        print(f"ERROR agent-history read: {len(by_id)} sessions start with {ident}; give more of the id")
        for (runtime, session_id), files in list(by_id.items())[:10]:
            print(f"{runtime} | {session_id} | {file_newest_first(files)[0].path}")
        return 2

    (runtime, session_id), files = next(iter(by_id.items()))
    ordered = file_newest_first(files)
    chosen = ordered[0]
    errors: list[dict[str, Any]] = []
    if args.yours and runtime in {"claude", "codex"}:
        log = READ_PARSERS[runtime](chosen.path, errors, typed_only=True)
    else:
        log = READ_PARSERS[runtime](chosen.path, errors)
    if runtime == "agy":
        info = agy_conversations(chosen.path.parents[4], errors, session_id).get(session_id, {})
        log.meta["title"] = log.meta["title"] or info.get("title", "")
        log.note_cwd(info.get("cwd"))

    # An entry without its own time (some tool output) belongs to the entry before it.
    last_ts: dt.datetime | None = None
    for entry in log.entries:
        entry["ts"] = entry["ts"] or last_ts
        last_ts = entry["ts"]

    chain = session_chain(args, runtime, session_id, log)
    memory_dirs, rule_files = standing_rule_places(args, runtime, chosen.path, log.meta["cwd"])
    if args.yours:
        sources = [(item["id"], item["log"]) for item in reversed(chain) if item["log"] is not None]
        entries = typed_messages(sources + [(session_id, log)])
    else:
        entries = log.entries
    after = parse_time_value(args.after) if args.after else None
    if after is not None:
        # Times print to the second, so compare at that precision or the last
        # entry of the previous read comes back again.
        entries = [entry for entry in entries if entry["ts"] is not None and entry["ts"].replace(microsecond=0) > after]
    last_n = args.last if args.last is not None else (0 if args.yours else READ_DEFAULT_LAST)
    preview_chars = args.max_preview_chars if args.max_preview_chars is not None else (2000 if args.yours else READ_PREVIEW_CHARS)
    shown = entries[-last_n:] if last_n > 0 else entries

    ctx = RunContext(
        command="read",
        runtime=runtime,
        cwd=Path(os.getcwd()),
        scope="session",
        window=None,
        output_root=Path(args.output_root).expanduser() if args.output_root else None,
        codex_home=Path.home(),
        claude_home=Path.home(),
        pi_home=Path.home(),
        prime_home=Path.home(),
        limit=last_n,
        page=1,
        max_preview_chars=preview_chars,
        fmt="summary",
        include_sidechains=False,
    )
    run_dir = ensure_run_dir(ctx)
    first_ts = next((e["ts"] for e in log.entries if e["ts"]), None)
    activity = f"{iso_or_empty(first_ts) or 'unknown'} to {iso_or_empty(last_ts) or 'unknown'}"
    header = [
        f"session: {runtime} {session_id}",
        f"title: {log.meta['title'] or '-'}",
        f"project: {log.meta['cwd'] or '-'}",
        f"activity: {activity}",
        f"transcript: {chosen.path}",
    ]
    if len(ordered) > 1:
        header.append("older copies: " + ", ".join(str(item.path) for item in ordered[1:]))
    for index, item in enumerate(chain):
        where = str(item["path"]) if item["path"] else f"(not on this machine: {item['named']})"
        header.append(f"{'continues' if index == 0 else '  which continues'}: {item['id']} {where}")
    if memory_dirs:
        header.append("memory: " + ", ".join(memory_dirs))
    if rule_files:
        header.append("instructions: " + ", ".join(rule_files))
    read_again = read_command(args, runtime, session_id)
    if chain and not args.yours:
        header.append(f"everything the user wrote, from the first session: {read_again} --yours")

    if run_dir is not None:
        transcript_md = run_dir / ("yours.md" if args.yours else "transcript.md")
        with transcript_md.open("w", encoding="utf-8") as handle:
            handle.write(f"# {runtime} session {session_id}\n\n")
            handle.write("\n".join(f"- {line}" for line in header[1:]) + "\n")
            scope_note = f"entries after {iso_or_empty(after)}" if after else "every entry"
            what = "the user's own messages, from the first session on" if args.yours else scope_note
            handle.write(f"- this file: {what}, untruncated\n\n")
            for entry in entries:
                where = f" · {entry['session']}" if args.yours else ""
                handle.write(f"### {iso_or_empty(entry['ts']) or 'unknown-time'} · {entry['role']}{where}\n\n{entry['text']}\n\n")
        write_jsonl(
            run_dir / "entries.jsonl",
            [
                {k: (iso_or_empty(v) if k == "ts" else v) for k, v in entry.items() if k != "preview"}
                for entry in entries
            ],
        )
        write_jsonl(run_dir / "errors.jsonl", errors)

    saved = f"; run={run_dir}" if run_dir else ""
    span = f" after {iso_or_empty(after)}" if after else ""
    kind = "messages from the user" if args.yours else "entries"
    print(
        f"OK agent-history read: {len(entries)} {kind}{span}; showing the last {len(shown)}{saved}"
    )
    for line in header:
        print(line)
    if run_dir is not None:
        print(f"readable copy: {transcript_md}")
    print("")
    for entry in shown:
        who = f"{entry['session'][:8]} | user" if args.yours else entry["role"]
        if args.full or preview_chars <= 0:
            rendered = entry["text"]
        else:
            text = entry.get("preview") or entry["text"]
            if entry["role"] == "tool result":
                text = cap_keeping_ends(re.sub(r"\s+", " ", text).strip(), preview_chars)
            rendered = preview_text(text, preview_chars + 40)
        print(f"{iso_or_empty(entry['ts']) or 'unknown-time'} | {who} | {rendered}")
    print("")
    if run_dir is not None and len(shown) < len(entries):
        print(f"earlier entries: {transcript_md}")
    newest = entries[-1]["ts"] if args.yours and entries else last_ts
    if newest is not None:
        flag = " --yours" if args.yours else ""
        print(f"next time: {read_again}{flag} --after {iso_or_empty(newest)}")
    return 0


def add_common_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--runtime", required=True, choices=("codex", "claude", "pi", "prime", "agy"))
    parser.add_argument("--cwd", default=os.getcwd())
    parser.add_argument("--scope", default="current-project", choices=("current-project", "all-projects"))
    parser.add_argument("--since", default="24h")
    parser.add_argument("--until", default=None)
    parser.add_argument("--include-sidechains", action="store_true")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    parser.add_argument("--max-results", type=int, default=DEFAULT_MAX_RESULTS)
    parser.add_argument("--page", type=int, default=1)
    parser.add_argument("--format", default="summary", choices=("summary", "jsonl"))
    parser.add_argument("--max-preview-chars", type=int, default=DEFAULT_PREVIEW_CHARS)
    add_home_options(parser)


def add_home_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--output-root", help="directory on the machine writing the results (default: managed scratch when available)")
    # No default: without the flag, every Codex or Claude home on the machine is read.
    parser.add_argument("--codex-home", default=None, help="read only this Codex home")
    parser.add_argument("--claude-home", default=None, help="read only this Claude config folder")
    parser.add_argument("--pi-home", default=str(Path.home() / ".pi"))
    parser.add_argument("--prime-home", default=str(Path.home() / ".prime"))
    parser.add_argument("--agy-home", default=None, help="read only this native Antigravity CLI home")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agent_history.py")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("sessions", "prompts", "commands", "goals"):
        child = sub.add_parser(name)
        add_common_options(child)
        child.set_defaults(func=execute_search_command)
    search = sub.add_parser("search")
    add_common_options(search)
    search.add_argument("query", nargs="*")
    search.add_argument("--regex", default=None)
    search.set_defaults(func=execute_search_command)

    read = sub.add_parser("read", help="open one session by its id or id prefix and show what happened in it")
    read.add_argument("session", help="session or thread id, or at least its first 8 characters")
    read.add_argument("--runtime", default=None, choices=READ_RUNTIMES, help="look only in this runtime")
    read.add_argument("--after", default=None, help="only entries after this time, e.g. the 'next time' value of the last read")
    read.add_argument("--yours", action="store_true", help="only what the user typed, across this session and the earlier sessions it continues")
    read.add_argument("--last", type=int, default=None, help=f"entries to print; 0 prints all (default {READ_DEFAULT_LAST}, all with --yours)")
    read.add_argument("--max-preview-chars", type=int, default=None, help="stdout preview width; 0 disables stdout truncation")
    read.add_argument("--full", action="store_true", help="print untruncated entry text and full tool-call arguments to stdout")
    add_home_options(read)
    read.set_defaults(func=cmd_read)

    locate = sub.add_parser("locate", help="find the machines holding a transcript by ID; searches filenames only")
    locate.add_argument("session")
    locate.add_argument("--runtime", choices=READ_RUNTIMES)
    locate.add_argument("--format", default="summary", choices=("summary", "jsonl"))
    add_home_options(locate)
    locate.set_defaults(func=cmd_locate)

    show = sub.add_parser("show")
    show.add_argument("--run", required=True)
    show.add_argument("--id", required=True)
    show.add_argument("--context", type=int, default=3)
    show.add_argument("--raw", action="store_true")
    show.add_argument("--max-chars", type=int, default=2000)
    show.set_defaults(func=cmd_show)
    for child in sub.choices.values():
        child.add_argument("--machine", help="machines skill name or alias, local, or all (locate defaults to all)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    argv = list(sys.argv[1:] if argv is None else argv)
    worker = argv == ["--history-worker"]
    if worker:
        request = json.load(sys.stdin)
        # The caller's timeout ends only its own ssh. This ends the search here, even inside a long SQLite read.
        signal.alarm(request.get("timeout", 0))
        argv = request["argv"]
        history_fleet.worker_machine = request["machine"]
        history_fleet.worker_remote = request.get("remote", True)
    args = parser.parse_args(argv)
    try:
        if worker:
            if request.get("cwd") is not None:
                args.cwd = request["cwd"]
        else:
            selector = args.machine or ("all" if args.command == "locate" else "local")
            if selector.casefold() != "local":
                return history_fleet.dispatch(args, argv, selector)
        status = args.func(args)
        # SSH also returns code 1 for a Python crash. Reserve 4 for a confirmed miss.
        return 4 if worker and status == 1 else status
    except (HistoryError, ValueError) as exc:
        print(f"ERROR agent-history {getattr(args, 'command', 'unknown')}: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
