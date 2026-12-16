import json
import os
import shlex
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from test_agent_history import SCRIPT, write_jsonl


ID = "0150abcd-1111-4111-8111-123456789012"
OTHER = "0150abcd-2222-4222-8222-123456789012"
PACKAGE = Path(".agents/skills/agent-history/scripts")


class ManagedFleetTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.local = self.root / "caller"
        self.remote = self.root / "studio user"
        self.project = Path("workspace/repo with spaces")
        self.now = datetime.now(timezone.utc).isoformat()
        self.bin = self.root / "bin"
        self.bin.mkdir()
        # Do not let subprocesses discover or allocate on the test runner's fleet.
        (self.bin / "sitecustomize.py").write_text(
            "import os, pwd, types\n"
            "pwd.getpwuid = lambda uid: types.SimpleNamespace(pw_dir=os.environ.get('OS_HOME', os.environ['HOME']))\n"
        )
        for home in [self.local, self.remote]:
            (home / self.project).mkdir(parents=True)
            (home / PACKAGE).mkdir(parents=True)
            for name in ("agent_history.py", "history_fleet.py"):
                shutil.copy(SCRIPT.with_name(name), home / PACKAGE / name)
        (self.local / ".devcluster").mkdir()
        (self.local / ".devcluster/machine").write_text("caller")
        self.targets = [dict(id="caller", name="Caller", ssh="user@caller"),
                        dict(id="studio", name="Mac Studio", aliases=["the Studio"], ssh="agents@test"),
                        dict(id="air", name="Personal Air", ssh="never@air", agent_work=False)]
        self.inventory()
        self.log = self.root / "ssh.jsonl"
        ssh = self.bin / "ssh"
        ssh.write_text("""#!/usr/bin/env python3
import json, os, subprocess, sys
request = sys.stdin.read()
with open(os.environ['FAKE_LOG'], 'a') as f:
    print(json.dumps([sys.argv[-2], sys.argv[-1], json.loads(request)]), file=f)
if sys.argv[-2] != 'agents@test':
    print('offline', file=sys.stderr)
    sys.exit(255)
env = dict(os.environ, HOME=os.environ['REMOTE_HOME'])
sys.exit(subprocess.run(['/bin/sh', '-c', sys.argv[-1]], env=env, cwd=env['HOME'], input=request, text=True).returncode)
""")
        ssh.chmod(0o755)

    def inventory(self):
        path = self.local / ".agents/skills/machines/references/machines.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(dict(machines=self.targets)))

    def call(self, *args, **extra):
        env = dict(os.environ, HOME=str(self.local), PATH=str(self.bin) + ":" + os.environ["PATH"],
                   REMOTE_HOME=str(self.remote), FAKE_LOG=str(self.log), PYTHONPATH=str(self.bin))
        for key in ("CODEX_HOME", "CODEX_SQLITE_HOME", "CLAUDE_CONFIG_DIR"):
            env.pop(key, None)
        env.update(extra)
        return subprocess.run([sys.executable, str(SCRIPT), *args], env=env, cwd=self.local/self.project,
                              capture_output=True, text=True, check=False)

    def agy(self, home, label, ident, *, short=False, project=None):
        store = home / ".gemini/antigravity-cli"
        if label:
            store = home / ".aimgr/agy" / label / "home/.gemini/antigravity-cli"
        filename = "transcript.jsonl" if short else "transcript_full.jsonl"
        path = store / "brain" / ident / ".system_generated/logs" / filename
        write_jsonl(path, [dict(type="USER_INPUT", source="USER_EXPLICIT", created_at=self.now,
                                content="<USER_REQUEST>\nFind the badge.\n</USER_REQUEST>")])
        write_jsonl(store/"history.jsonl", [dict(conversationId=ident, workspace=str(home / (project or self.project)))])
        return store

    def allocator(self, home, disk):
        helper = home / ".devcluster/config/files/cleanup/job-space.py"
        helper.parent.mkdir(parents=True, exist_ok=True)
        helper.write_text(f"""from pathlib import Path
import sys
assert sys.argv[1:] == ["--scratch", "pod-work/agents/agent-history/runs"]
scratch = Path({str(disk)!r}) / sys.argv[2] / "scratch"
scratch.mkdir(parents=True, exist_ok=True)
print(scratch)
""")
        return helper

    def test_managed_defaults_follow_the_writer_including_private_home(self):
        self.agy(self.remote, "managed", ID)
        self.agy(self.local, "managed", OTHER)
        drive = self.root.resolve() / "receiver SSD"
        helper = self.allocator(self.remote, drive)
        result = self.call("search", "--runtime", "agy", "--machine", "studio", "--format", "jsonl", "badge")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        hit = json.loads(result.stdout)
        run = Path(hit["run"])
        self.assertEqual(run.parent, drive / "pod-work/agents/agent-history/runs/scratch")
        self.assertTrue((run / "results.jsonl").is_file())
        helper.unlink()
        show = self.call("show", "--machine", "studio", "--run", str(run), "--id", hit["id"])
        self.assertIn("Find the badge", show.stdout)
        self.allocator(self.root / "real user", drive)
        read = self.call("read", OTHER, OS_HOME=str(self.root / "real user"))
        self.assertIn(f"run={run.parent}/", read.stdout)
        self.assertTrue(list(run.parent.glob("*-read-*/entries.jsonl")))

    def test_sender_paths_do_not_create_receiver_directories(self):
        self.agy(self.remote, "managed", ID)
        drive = self.root.resolve() / "receiver"
        self.allocator(self.remote, drive)
        sender = self.local / "pod-work/agents/other/job/scratch"
        args = ("read", ID, "--machine", "studio", "--output-root")
        refused = self.call(*args, str(sender))
        self.assertFalse(sender.exists())
        self.assertIn("omit --output-root", refused.stdout + refused.stderr)
        valid = drive / "pod-work/cratejoy/qa/seat/job/scratch/test"
        valid.mkdir(parents=True)
        self.assertIn(f"run={valid}/", self.call(*args, str(valid)).stdout)
        link = valid.parent / "link"
        link.symlink_to(valid)
        self.assertEqual(self.call(*args, str(link)).returncode, 2)
        self.agy(self.local, "managed", ID)
        self.allocator(self.local, drive)
        local = self.call("read", ID, "--machine", "caller", "--output-root", str(sender))
        self.assertIn(f"run={sender}/", local.stdout)

    def test_existing_receiver_scratch_in_both_job_layouts(self):
        self.agy(self.remote, "managed", ID)
        drive = self.root.resolve() / "receiver"
        self.allocator(self.remote, drive)
        for job in ("pokerskill/pod-1462/job-qa/ST-21528", "pokerskill/job-seat/ST-1",
                    "pod-42/job-qa/work/ST-2", "cratejoy/system/seat/work/ST-3", "agents/seat/work"):
            with self.subTest(job=job):
                target = drive / "pod-work" / job / "scratch"
                target.mkdir(parents=True)
                result = self.call("read", ID, "--machine", "studio", "--output-root", str(target))
                self.assertIn(f"run={target}/", result.stdout)

    def test_no_disk_keeps_text_json_paging_and_read(self):
        self.agy(self.remote, "managed", ID)
        self.agy(self.remote, "two", OTHER)
        self.allocator(self.remote, self.remote).write_text("raise SystemExit('below floor')")
        args = ("sessions", "--runtime", "agy", "--machine", "studio", "--limit", "1")
        result = self.call(*args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("next page:", result.stdout)
        self.assertNotIn("show:", result.stdout)
        self.assertIn("not saved", result.stderr)
        hit = json.loads(self.call(*args, "--format", "jsonl").stdout)
        self.assertIn("id", hit)
        self.assertEqual(hit["machine"], "studio")
        self.assertNotIn("run", hit)
        read = self.call("read", ID, "--machine", "studio", "--full")
        self.assertEqual(read.returncode, 0, read.stdout + read.stderr)
        self.assertIn("Find the badge", read.stdout)
        self.assertIn("not saved", read.stderr)
        self.assertNotIn("readable copy:", read.stdout)
        self.assertNotIn("run=", read.stdout)
        self.assertNotIn("earlier entries:", read.stdout)

    def test_native_managed_retired_and_overrides(self):
        native = self.agy(self.local, None, ID)
        self.agy(self.local, "pooled", ID)
        retired = self.agy(self.local, ".inactive-old-backup", OTHER, short=True)
        self.agy(self.local, ".login-temporary", "staging-only")
        args = ("--runtime", "agy", "--output-root", str(self.root / "runs"))
        result = self.call("sessions", *args, "--format", "jsonl")
        self.assertEqual({json.loads(r)["session_id"] for r in result.stdout.splitlines()}, {ID, OTHER})
        found = self.call("read", OTHER, *args)
        self.assertEqual(found.returncode, 0, found.stderr)
        self.assertIn(str(retired), found.stdout)
        self.assertIn(str(self.local / self.project), found.stdout)
        self.assertIn("Find the badge", found.stdout)
        self.assertEqual(self.call("read", OTHER, *args, "--agy-home", str(native)).returncode, 1)

    def test_codex_account_alias_shared_sqlite_and_separate_archived_store(self):
        shared = self.local / "custom-settings"
        managed = self.local / ".aimgr/accounts/openai-codex/a/homes/b"
        archive = self.local / ".aimgr/accounts/openai-codex/c/homes/d"
        managed.mkdir(parents=True)
        archive.mkdir(parents=True)
        path = shared / "sessions/2026/11/01" / f"rollout-date-{ID}.jsonl"
        write_jsonl(path, [dict(type="session_meta", payload=dict(id=ID, cwd=str(self.local / self.project)))])
        for home in [managed, archive]:
            (home / "sessions").symlink_to(shared / "sessions")
        write_jsonl(archive / "archived_sessions" / f"rollout-date-{OTHER}.jsonl",
                    [dict(type="session_meta", payload=dict(id=OTHER, cwd=str(self.local / self.project)))])
        with sqlite3.connect(shared / "state_5.sqlite") as db:
            db.execute("create table threads(id, cwd, title, updated_at, rollout_path)")
            db.execute("insert into threads values(?,?,?,?,?)", (ID, str(self.local / self.project),
                       "Indexed account session", self.now, str(path)))
        options = ("--runtime", "codex", "--output-root", str(self.root / "runs"))
        result = self.call("sessions", *options, "--format", "jsonl", CODEX_HOME=str(managed))
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = [json.loads(r) for r in result.stdout.splitlines()]
        self.assertCountEqual([r["thread_id"] for r in rows], [ID, OTHER])
        self.assertIn("Indexed account session", result.stdout)
        self.assertEqual(self.call("read", OTHER, *options).returncode, 0)
        self.assertEqual(self.call("read", OTHER, *options, "--codex-home", str(managed)).returncode, 1)

    def test_locate_only_uses_inventory_and_preserves_copies_ambiguity_and_partial_results(self):
        self.agy(self.local, "one", ID)
        self.agy(self.remote, "two", ID)
        self.agy(self.remote, ".inactive-three", OTHER)
        self.targets.append(dict(id="down", name="offline", ssh="nobody@offline"))
        self.inventory()
        result = self.call("locate", "0150abcd", "--runtime", "agy", "--format", "jsonl")
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn("down", result.stderr)
        rows = [json.loads(r) for r in result.stdout.splitlines()]
        self.assertCountEqual([(r["machine"], r["session_id"]) for r in rows],
                              [("caller", ID), ("studio", ID), ("studio", OTHER)])
        self.assertNotIn("Find the badge", result.stdout)
        self.assertNotIn("never@air", self.log.read_text())
        for name in ("Personal Air", "unknown"):
            self.assertEqual(self.call("read", ID, "--machine", name).returncode, 2)
        self.assertEqual(self.call("read", "0150abcd", "--machine", "studio").returncode, 2)
        absent = self.call("locate", "deadbeef", "--machine", "the Studio", "--format", "jsonl")
        self.assertEqual((absent.returncode, absent.stdout), (1, ""))
        self.assertEqual(self.call("read", ID, "--machine", "all").returncode, 2)

    def test_remote_alias_portable_project_quoted_evidence_and_followups(self):
        self.agy(self.remote, "managed", ID)
        self.agy(self.remote, "other-project", OTHER, project=Path("workspace/different"))
        root = str(self.root / "reports with spaces")
        result = self.call("search", "--runtime", "agy", "--machine", "the Studio", "--output-root", root,
                           "--format", "jsonl", "badge", "$(never-run) '")
        rows = [json.loads(r) for r in result.stdout.splitlines()]
        self.assertEqual([(r["machine"], r["session_id"]) for r in rows], [("studio", ID)])
        row = rows[0]
        detail = self.call("show", "--machine", row["machine"], "--run", row["run"], "--id", row["id"])
        self.assertIn("Find the badge", detail.stdout)
        route, command, request = json.loads(self.log.read_text().splitlines()[0])
        self.assertEqual(route, "agents@test")
        self.assertNotIn("never-run", command)
        self.assertEqual(request["cwd"], "~/" + str(self.project))
        read = self.call("read", ID, "--machine", "Mac Studio", "--output-root", root)
        self.assertIn("next time:", read.stdout)
        self.assertIn("read --machine studio", read.stdout)
        self.assertIn("Find the badge", read.stdout)
        discovery = self.call("sessions", "--runtime", "agy", "--machine", "all", "--output-root", root)
        self.assertIn("show --machine studio", discovery.stdout)
        pages = self.call("sessions", "--runtime", "agy", "--machine", "studio", "--scope", "all-projects",
                          "--limit", "1", "--output-root", root)
        followup = next(line for line in pages.stdout.splitlines() if line.startswith("next page:"))
        self.assertIn("sessions --machine studio", followup)
        self.assertIn("--limit 1", followup)
        next_args = shlex.split(followup.removeprefix("next page: "))[2:]
        page2 = self.call(*next_args)
        self.assertEqual(page2.returncode, 0, page2.stderr)
        self.assertEqual((ID in pages.stdout, OTHER in pages.stdout), (OTHER in page2.stdout, ID in page2.stdout))

    def test_missing_inventory_leaves_local_queries_available(self):
        (self.local / ".agents/skills/machines/references/machines.json").unlink()
        self.agy(self.local, "one", ID)
        self.assertEqual(self.call("locate", ID, "--machine", "local").returncode, 0)
        self.assertEqual(self.call("locate", ID).returncode, 2)

    def test_fleet_search_allows_limit_above_20_and_rejects_non_positive(self):
        self.agy(self.remote, "managed", ID)
        root = str(self.root / "runs")
        high = self.call("sessions", "--runtime", "agy", "--machine", "all", "--limit", "50", "--output-root", root)
        self.assertEqual(high.returncode, 0, high.stdout + high.stderr)
        self.assertIn(ID, high.stdout)
        zero = self.call("sessions", "--runtime", "agy", "--machine", "all", "--limit", "0", "--output-root", root)
        self.assertEqual(zero.returncode, 2)
