"""Resolve history requests with the machines skill's inventory and SSH routes."""

from __future__ import annotations

import json
import re
import shlex
import socket
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


INSTALLED = '.agents/skills/agent-history/scripts/agent_history.py'
# The command is constant. Search expressions, paths, and IDs travel as JSON on stdin.
REMOTE = f'PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin exec python3 "$HOME/{INSTALLED}" --history-worker'
worker_machine = ""
worker_remote = False


def followup(command: str) -> str:
    if worker_machine:
        return f'python3 "$HOME/{INSTALLED}" {command} --machine {shlex.quote(worker_machine)}'
    return f"python3 {shlex.quote(str(Path(__file__).with_name('agent_history.py').resolve()))} {command}"


def inventory() -> list[dict]:
    path = Path.home() / ".agents/skills/machines/references/machines.json"
    try:
        return json.loads(path.read_text())["machines"]
    except (OSError, ValueError, KeyError) as exc:
        raise ValueError(f"cannot read the machines skill inventory at {path}: {exc}") from exc


def normalize(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def names(machine: dict) -> set[str]:
    return {normalize(v) for v in (machine["id"], machine["name"], *machine.get("match", []),
                                   *machine.get("aliases", []), machine["ssh"].split("@")[-1])}


def this_machine(machines: list[dict]) -> str:
    marker = Path.home() / ".devcluster/machine"
    if marker.is_file():
        machine_id = marker.read_text().strip()
        if any(m["id"] == machine_id for m in machines):
            return machine_id
    host = normalize(socket.gethostname().split(".")[0])
    return next((m["id"] for m in machines if host in names(m)), "")


def portable_cwd(value: str) -> str:
    # Keep a target's absolute path as supplied; translate this user's project to the target user.
    if value.startswith("~/"):
        return value
    path = Path(value).expanduser().absolute()
    for candidate, home in ((path, Path.home()), (path.resolve(), Path.home().resolve())):
        if candidate.is_relative_to(home):
            return str(Path("~") / candidate.relative_to(home))
    return str(path)


def run_machine(machine: dict, local: str, argv: list[str], cwd: str | None, timeout: int):
    if machine["id"] == local:
        command = [sys.executable, str(Path(__file__).with_name('agent_history.py')), "--history-worker"]
    else:
        command = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "-o", "ServerAliveInterval=10",
                   "-o", "ServerAliveCountMax=2", "--", machine["ssh"], REMOTE]
    request = json.dumps({"machine": machine["id"], "argv": argv, "cwd": cwd, "remote": machine["id"] != local,
                          "timeout": timeout})
    try:
        result = subprocess.run(command, input=request, capture_output=True, text=True, timeout=timeout)
        return result.returncode, result.stdout, result.stderr
    except (OSError, subprocess.TimeoutExpired) as exc:
        reason = f"timed out after {timeout}s" if isinstance(exc, subprocess.TimeoutExpired) else str(exc)
        return 3, "", reason


def dispatch(args, argv: list[str], selector: str) -> int:
    machines = inventory()
    local = this_machine(machines)
    multiple = selector.casefold() == "all"
    if multiple:
        if args.command in {"read", "show"}:
            raise ValueError("choose one machine to read a transcript or show a hit; locate <id> finds its machine")
        if hasattr(args, "limit") and args.limit < 1:
            raise ValueError("fleet search requires --limit >= 1")
        targets = [m for m in machines if m.get("agent_work", True)]
    else:
        targets = [m for m in machines if normalize(selector) in names(m)]
        if len(targets) != 1:
            raise ValueError(f"unknown or ambiguous machine {selector!r}; see machines list")
        if not targets[0].get("agent_work", True):
            raise ValueError(f"{targets[0]['name']} is excluded from agent work by the machines skill")
    if not targets:
        raise ValueError("machines inventory has no eligible machines")
    cwd = portable_cwd(args.cwd) if hasattr(args, "cwd") else None
    timeout = 30 if args.command == "locate" else 120
    jsonl = getattr(args, "format", "") == "jsonl"
    any_match, partial = False, False
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [(m, pool.submit(run_machine, m, local, argv, cwd, timeout)) for m in targets]
        for machine, future in futures:
            code, stdout, stderr = future.result()
            if stderr:
                print(f"[{machine['id']}] {stderr.rstrip()}", file=sys.stderr)
            if code not in (0, 4):
                partial = True
                print(f"[{machine['id']}] history lookup failed (exit {code})", file=sys.stderr)
                if stdout:
                    print(stdout.rstrip(), file=sys.stderr)
                if not multiple:
                    return code if code != 1 else 3
                continue
            if stdout and not (multiple and args.command == "locate" and code == 4):
                if not jsonl and args.command != "locate":
                    print(f"[{machine['id']}]")
                print(stdout, end="")
            if code == 0:
                any_match = True
            if not multiple:
                return 1 if code == 4 else code
    if partial:
        return 3
    if args.command == "locate" and not any_match:
        if not jsonl:
            print(f"NO_MATCH {args.session} across {len(targets)} machines")
        return 1
    return 0
