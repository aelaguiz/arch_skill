"""`decision_deck.py serve` outlives the session that ran it (decision_deck_detach.py).

serve starts the server again in its own session and returns once it prints its URL. These tests start serve the way
an agent session does (a shell in its own process group that stays running), kill that whole group as the session's
end does, and post a pick to the deck; a refusal still reaches the caller with its code and reason; and a second
launch into the same server log reports its own server, never the lines the first one left there. With fake children:
another launch's URL and PID lines appended to the same log at the same time are never relayed, and a copy that
ignores TERM past the readiness timeout is killed before serve returns.
"""
import json
import os
import signal
import subprocess
import sys
import time
import unittest
import urllib.request
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import decision_deck_detach as detach  # noqa: E402
from test_decision_deck_spec import TempDirCase  # noqa: E402

TOOL = Path(__file__).resolve().parent / "decision_deck.py"


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def parse(stdout: str) -> dict:
    """The URL, PID and LOG lines serve printed: {"URL": url, "PID": pid, "LOG": path}."""
    out = {}
    for line in stdout.splitlines():
        head, _, rest = line.partition(" ")
        if head in ("URL", "PID", "LOG"):
            out[head] = rest.split()[0]
    return out


@unittest.skipIf(os.name != "posix", "detaching uses a POSIX session")
class DetachTest(TempDirCase):
    def setUp(self):
        super().setUp()
        env = dict(os.environ)
        env.pop(detach.FOREGROUND_ENV, None)          # serve as every caller does: detached
        self.env = env
        self.ledger = self.spec_path.parent / "ledger.jsonl"
        self.pids = []
        self.addCleanup(self.stop_servers)

    def stop_servers(self):
        for pid in self.pids:                         # a detached server is nobody's child: stop it by its pid
            if alive(pid):
                os.kill(pid, signal.SIGTERM)
        end = time.monotonic() + 5
        while any(alive(p) for p in self.pids) and time.monotonic() < end:
            time.sleep(0.05)

    def serve(self, *extra):
        run = subprocess.run([sys.executable, str(TOOL), "serve", "--spec", str(self.spec_path), "--ledger",
                              str(self.ledger), *extra], capture_output=True, text=True, timeout=60, env=self.env)
        got = parse(run.stdout)
        if "PID" in got:
            self.pids.append(int(got["PID"]))
        return run, got

    def test_the_server_survives_the_session_that_started_it(self):
        cmd = (f"'{sys.executable}' '{TOOL}' serve --spec '{self.spec_path}' --ledger '{self.ledger}'; sleep 60")
        session = subprocess.Popen(["/bin/sh", "-c", cmd], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                   text=True, start_new_session=True, env=self.env)   # a session's background shell
        try:
            url = session.stdout.readline().split()[1]
            pid = int(session.stdout.readline().split()[1])
            self.pids.append(pid)
            log = session.stdout.readline()
        finally:
            os.killpg(session.pid, signal.SIGKILL)     # the session ends: its shell's whole group is killed
            session.communicate(timeout=5)
        self.assertTrue(log.startswith("LOG "), log)  # serve returned once the server was up
        time.sleep(0.3)
        self.assertTrue(alive(pid))
        body = json.dumps({"decision_id": "D1", "option_id": "split", "note": "", "ts": "t1"}).encode()
        req = urllib.request.Request(url + "api/pick", data=body, method="POST",
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            self.assertEqual(resp.status, 200)
        picks = [json.loads(x) for x in self.ledger.read_text().splitlines() if x.strip()]
        self.assertEqual([(p["decision_id"], p["option_id"]) for p in picks if p.get("kind") == "pick"],
                         [("D1", "split")])
        self.assertIn("warning: no check stamp", detach.server_log_path(self.ledger).read_text())

    def test_a_refusal_reaches_the_caller_with_its_code_and_reason(self):
        run, got = self.serve("--require-checked")
        self.assertEqual((run.returncode, got), (2, {}))
        self.assertIn("refused: no check stamp", run.stderr)       # the server's own reason, relayed from its log
        self.spec_path.write_text("{}")
        run, got = self.serve()
        self.assertEqual((run.returncode, got), (2, {}))
        self.assertTrue(run.stderr.strip())

    def test_a_second_launch_reports_its_own_server(self):
        first, a = self.serve()
        second, b = self.serve()
        self.assertEqual((first.returncode, second.returncode), (0, 0), first.stderr + second.stderr)
        self.assertNotEqual(a["PID"], b["PID"])
        self.assertNotEqual(a["URL"], b["URL"])
        self.assertEqual(second.stdout.count("URL "), 1)          # the first launch's lines are not relayed again
        self.assertEqual(Path(b["LOG"]), detach.server_log_path(self.ledger).resolve())

    def test_foreground_keeps_serve_in_this_process(self):
        proc = subprocess.Popen([sys.executable, str(TOOL), "serve", "--spec", str(self.spec_path), "--ledger",
                                 str(self.ledger)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                                env=dict(self.env, **{detach.FOREGROUND_ENV: "1"}))
        try:
            self.assertTrue(proc.stdout.readline().startswith("URL "))
            self.assertEqual(int(proc.stdout.readline().split()[1]), proc.pid)   # the server is serve itself
        finally:
            proc.terminate()
            proc.communicate(timeout=10)
        self.assertFalse(detach.server_log_path(self.ledger).exists())


# A fake server copy: another launch's URL and PID pair, its own, then another's again, each pair in one write.
INTERLEAVED = """import os, sys, time
for pair in ("URL http://127.0.0.1:1111/\\nPID 1111  ledger a\\n",
             f"URL http://127.0.0.1:2222/\\nPID {os.getpid()}  ledger b\\n",
             "warning: no check stamp\\nURL http://127.0.0.1:3333/\\nPID 3333  ledger c\\n"):
    sys.stdout.write(pair); sys.stdout.flush()
time.sleep(60)
"""
DEAF = """import os, signal, sys, time
signal.signal(signal.SIGTERM, lambda *a: print("stopping: still busy", flush=True))
open(sys.argv[1], "w").write(str(os.getpid()))
time.sleep(60)
"""


@unittest.skipIf(os.name != "posix", "detaching uses a POSIX session")
class FakeChildTest(TempDirCase):
    def run_detach(self, script, *args, wait_s=10.0):
        out, err = StringIO(), StringIO()
        with mock.patch.object(detach, "_command", lambda argv: [sys.executable, "-c", script, *args]), \
                redirect_stdout(out), redirect_stderr(err):
            code = detach.detach([], self.spec_path.parent / "ledger.jsonl", wait_s=wait_s)
        return code, out.getvalue().splitlines(), err.getvalue()

    def test_own_lines_keeps_only_the_url_paired_with_this_launchs_pid(self):
        lines = ["URL http://a/", "URL http://b/", "PID 22  ledger b", "PID 11  ledger a", "note", "URL http://c/"]
        self.assertEqual(detach.own_lines(lines, 22), (["URL http://b/", "PID 22  ledger b"], ["note"]))
        self.assertEqual(detach.own_lines(lines, 11), (["PID 11  ledger a"], ["note"]))    # its URL is not beside it
        self.assertEqual(detach.own_lines(lines, 33), ([], ["note"]))

    def test_another_launchs_url_and_pid_lines_are_never_relayed(self):
        code, out, err = self.run_detach(INTERLEAVED)
        pid = int(out[1].split()[1])
        self.addCleanup(lambda: alive(pid) and os.kill(pid, signal.SIGKILL))
        self.assertEqual(code, 0, err)
        self.assertEqual(out[0], "URL http://127.0.0.1:2222/")
        self.assertTrue(out[1].startswith(f"PID {pid}  ledger b"), out)
        self.assertEqual([x.split()[0] for x in out], ["URL", "PID", "LOG"])

    def test_a_copy_that_ignores_term_past_the_timeout_is_killed(self):
        pid_file = self.tmp / "pid"
        with mock.patch.object(detach, "STOP_WAIT_S", 0.5):
            code, out, err = self.run_detach(DEAF, str(pid_file), wait_s=1.5)
        self.assertEqual((code, out), (1, []))
        self.assertIn("no URL from the server within", err)
        self.assertIn("stopping: still busy", err)                  # what it wrote after the TERM is relayed
        self.assertFalse(alive(int(pid_file.read_text())))

    def test_a_ledger_in_a_folder_not_made_yet_gets_its_log_there(self):
        ledger = self.tmp / "new" / "round" / "ledger.jsonl"
        out, err = StringIO(), StringIO()
        with mock.patch.object(detach, "_command", lambda argv: [sys.executable, "-c", INTERLEAVED]), \
                redirect_stdout(out), redirect_stderr(err):
            code = detach.detach([], ledger, wait_s=10.0)
        pid = int(out.getvalue().splitlines()[1].split()[1])
        self.addCleanup(lambda: alive(pid) and os.kill(pid, signal.SIGKILL))
        self.assertEqual(code, 0, err.getvalue())
        self.assertTrue(detach.server_log_path(ledger).is_file())


if __name__ == "__main__":
    unittest.main()
