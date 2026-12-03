"""`decision_deck.py serve` outlives the session that ran it: the server starts again in its own session.

A server started as one of an agent session's background shells sits in that shell's process group, and nohup only
ignores SIGHUP, so the session's end can take the server with it and the owner's next click has nowhere to land.
cmd_serve calls detach() unless DECISION_DECK_FOREGROUND=1, which the detached copy, the tests and a supervisor set.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

FOREGROUND_ENV = "DECISION_DECK_FOREGROUND"  # "1": serve in this process (the detached copy, tests, a supervisor)
READY_WAIT_S = 60.0                          # how long serve waits for the detached server's URL
STOP_WAIT_S = 3.0                            # after that, how long a TERM gets before the copy is killed
TOOL = Path(__file__).resolve().parent / "decision_deck.py"


def server_log_path(ledger: Path) -> Path:
    """`<ledger stem>.server.log` beside the ledger: the detached server's own output (warnings, STOPPED)."""
    ledger = Path(ledger)
    return ledger.with_name(ledger.stem + ".server.log")


def _command(argv: list[str]) -> list[str]:
    return [sys.executable, str(TOOL), *argv]


def own_lines(lines: list[str], pid: int) -> tuple[list[str], list[str]]:
    """(stdout, stderr) lines to relay from what the log gained since this launch began. The server prints its URL
    and PID lines in one write (decision_deck.py serve), so they sit together even when another launch on the same
    ledger appends at the same time: only the URL line right before `PID <pid>` and that PID line go to stdout, and
    no other launch's URL or PID line is relayed at all; every other line goes to stderr."""
    out, err, own = [], [], f"PID {pid} "
    for k, line in enumerate(lines):
        if line.startswith("PID "):
            if line.startswith(own):
                out.append(line)
        elif line.startswith("URL "):
            if k + 1 < len(lines) and lines[k + 1].startswith(own):
                out.append(line)
        else:
            err.append(line)
    return out, err


def detach(argv: list[str], ledger: Path, wait_s: float = READY_WAIT_S) -> int:
    """Run this same serve again in its own session (setsid, no terminal, stdin closed) and return once it is up.

    In its own session, with init as its parent once this process returns, no kill aimed at the starting session's
    shells, process group or terminal reaches it. The copy's output goes to `<ledger stem>.server.log`; this process
    relays what the copy printed before its URL (warnings to stderr, its own URL and PID lines to stdout, own_lines)
    and returns 0 once the copy, still running, has printed its own PID line; the copy's exit code when it refused or
    stopped (1 for a stop with 0); or 1 when no URL came within `wait_s`, after a TERM and, if the copy is still
    running STOP_WAIT_S later, a KILL. Another launch's URL and PID lines in the same log never count."""
    log = server_log_path(ledger)
    try:
        log.parent.mkdir(parents=True, exist_ok=True)     # a new --ledger folder, as the server itself would make
        out = open(log, "ab")
        start = os.fstat(out.fileno()).st_size            # the log as this launch found it, read once it is open
    except OSError as exc:
        sys.stderr.write(f"decision_deck serve: cannot open the server log {log}: {exc}\n")
        return 2
    with out:
        proc = subprocess.Popen(_command(argv), stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                                start_new_session=True, close_fds=True, env=dict(os.environ, **{FOREGROUND_ENV: "1"}))

    def printed() -> list[str]:
        try:
            with open(log, "rb") as fh:
                fh.seek(start)
                return fh.read().decode("utf-8", "replace").splitlines()
        except OSError:
            return []

    def relay(lines: list[str]) -> None:
        out, err = own_lines(lines, proc.pid)
        sys.stderr.write("".join(x + "\n" for x in err))
        sys.stdout.write("".join(x + "\n" for x in out))
        sys.stdout.flush()

    deadline = time.monotonic() + wait_s
    while True:
        code = proc.poll()          # read before the log, so a copy that printed its PID and then died is caught
        lines = printed()
        if code is not None:                                 # refused, or stopped before or just after it was up
            relay(lines)
            if code == 0:
                sys.stderr.write(f"decision_deck serve: the server stopped at once (log {log})\n")
            return code or 1
        if any(x.startswith(f"PID {proc.pid} ") for x in lines) and proc.poll() is None:   # its own, still running
            relay(lines)
            print(f"LOG {log.resolve()}  (the server runs in its own session; stop it with kill <PID>)", flush=True)
            return 0
        if time.monotonic() >= deadline:
            proc.terminate()
            try:
                proc.wait(STOP_WAIT_S)
            except subprocess.TimeoutExpired:                # a copy that ignores TERM is not left running
                proc.kill()
                proc.wait()
            relay(printed())                                 # with what the copy wrote as it stopped
            sys.stderr.write(f"decision_deck serve: no URL from the server within {wait_s:.0f} s; stopped it "
                             f"(log {log})\n")
            return 1
        time.sleep(0.1)


SERVE_DESCRIPTION = (
    "Serve the round as one deck page and append each answer and comment to the ledger. Run it in the foreground, "
    "with no nohup or '&': it starts the server in its own session, so the server outlives the session that ran it, "
    "prints 'URL <url>', 'PID <pid>  ledger <path>  state <path>' and 'LOG <path>' once the server is up, and "
    "returns 0 (or the server's refusal code). The server's own output (warnings, 'STOPPED <reason>' when it ends) "
    "goes to <ledger stem>.server.log; stop it with kill <pid>. "
    f"{FOREGROUND_ENV}=1 keeps it in this process instead (tests, a supervisor, or a host that stops every process a "
    "command started). Open the URL in a browser on a machine that can reach the bind address. A deck whose server "
    "stopped is restarted with the same --spec, --ledger and --port: the page keeps unsent answers and sends them "
    "once it is back. A spec with no matching check stamp (decision_deck_check.py CLEAN) gets one warning and is "
    "served anyway; --require-checked refuses it. Exit 2 for a bad spec, a refused bind address or a refused "
    "unchecked spec.")
