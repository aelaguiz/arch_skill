"""A diff decision's attachments: the whole documents behind the redline (decision_deck_attachments.py).

The slide links each declared file by its label; each URL is /attachment/<sha16>.<ext> and serves the bytes read at
start with no-store, nosniff and, for HTML, a sandbox CSP; any other name is a 404. A restarted server answers the
same link for the same bytes, and a link to a file changed since is a 404, with no key or other file beside the
ledger. The spec refuses a path outside the folder, an absolute path, a symlink and an extension outside .txt, .md and
.html, and a file swapped for a symlink after that check is refused when serve reads it. `text` names each by its
label, the check stamp names an edited one, and the check's probe of its own server never goes through a proxy. A
server whose setup fails after it bound its port leaves the port free.
"""
import copy
import hashlib
import json
import os
import re
import socket
import sys
import threading
import urllib.error
import urllib.request
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import decision_deck_attachments as attachments  # noqa: E402
import decision_deck_check as check  # noqa: E402
import decision_deck_server as server  # noqa: E402
import decision_deck_spec as spec_mod  # noqa: E402
import decision_deck_stamp as stamp  # noqa: E402
from decision_deck_text import deck_text  # noqa: E402
from test_decision_deck_server import QuietHandler  # noqa: E402
from test_decision_deck_spec import TempDirCase, spec_dict  # noqa: E402

FILES = [("policy", "Full returns policy", "policy.txt", "text/plain; charset=utf-8", b"Refunds within one day.\n"),
         ("notes", "Counter notes", "notes.md", "text/plain; charset=utf-8", b"## Counter notes\n"),
         ("grid", "Price grid", "grid.html", "text/html; charset=utf-8", b"<!doctype html><p>Price grid</p>")]
HREF = re.compile(r'href="(/attachment/[^"]+)"')


def with_attachments() -> dict:
    """The shared spec, with D2 (the diff) declaring the three files and a second diff decision, D5, declaring one."""
    data = copy.deepcopy(spec_dict())
    d2 = data["decisions"][1]
    d2["attachments"] = {"files": [{"id": key, "label": label, "file": name} for key, label, name, _, _ in FILES]}
    d5 = copy.deepcopy(d2)
    d5.update(id="D5", title="Receipts", question="Print the new receipt line?",
              attachments={"files": [d2["attachments"]["files"][0]]})
    data["decisions"].append(d5)
    return data


def slide(html: str, did: str) -> str:
    return html.split(f'data-id="{did}"', 1)[1].split("</section>", 1)[0]


def get(url: str):
    with urllib.request.urlopen(url, timeout=5) as resp:
        return resp.read(), resp.headers


class AttachmentsTest(TempDirCase):
    def setUp(self):
        super().setUp()
        self.root = self.spec_path.parent
        for _, _, name, _, body in FILES:
            (self.root / name).write_bytes(body)
        (self.root / "unlisted.txt").write_text("Not declared", encoding="utf-8")
        (self.tmp / "outside.txt").write_text("Outside the folder", encoding="utf-8")
        (self.root / "linked.txt").symlink_to(self.tmp / "outside.txt")
        self.data = with_attachments()
        self.spec_path.write_text(json.dumps(self.data), encoding="utf-8")
        self.spec = self.load()

    def test_each_url_serves_its_files_bytes_by_content_hash_and_nothing_else_answers(self):
        served = check._Served(self.spec)
        with served as base:
            html = get(base + "/")[0].decode()
            hrefs = HREF.findall(slide(html, "D2"))
            self.assertEqual(len(hrefs), 3)
            for _, label, _, _, _ in FILES:
                self.assertIn(label, slide(html, "D2"))
            self.assertEqual(HREF.findall(slide(html, "D1")), [])
            self.assertEqual(HREF.findall(slide(html, "D5")), hrefs[:1])     # the same bytes: the same link
            self.assertEqual(served.attachment_problems(base), [])
            for url, (_, _, name, mime, body) in zip(hrefs, FILES):
                self.assertEqual(url, "/attachment/" + hashlib.sha256(body).hexdigest()[:16] + Path(name).suffix)
                got, headers = get(base + url)
                self.assertEqual(got, body)
                self.assertEqual(headers["Content-Type"], mime)
                self.assertEqual(headers["Cache-Control"], "no-store")
                self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
                csp = headers["Content-Security-Policy"]
                self.assertIn("sandbox", csp)
                self.assertNotIn("allow-", csp)
                self.assertIn("default-src 'none'", csp)
            sha = hrefs[0].rsplit("/", 1)[1].split(".")[0]
            for url in ["/unlisted.txt", "/policy.txt", "/attachment/policy.txt", f"/attachment/{sha}.html",
                        f"/attachment/{sha}", "/attachment/" + "0" * 16 + ".txt", f"/attachment/{sha}.txt/x",
                        "/attachment/%2e%2e%2funlisted.txt"]:
                with self.subTest(url=url), self.assertRaises(urllib.error.HTTPError) as caught:
                    get(base + url)
                self.assertEqual(caught.exception.code, 404)
            (self.root / "policy.txt").write_text("Changed after serve started", encoding="utf-8")
            self.assertEqual(get(base + hrefs[0])[0], FILES[0][4])           # the bytes read at start

    def test_the_check_names_an_attachment_link_the_server_does_not_answer(self):
        served = check._Served(self.spec)
        with served as base:
            served.srv.attachment_urls[("D2", "policy")] += "x"               # a link the server does not answer
            problems = served.attachment_problems(base)
        self.assertEqual(problems, ["DEADLINK D2: attachment 'Full returns policy' (HTTP 404)"])

    def test_the_spec_refuses_a_path_outside_the_folder_a_symlink_and_other_extensions(self):
        (self.root / "old.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        for name in ("../outside.txt", str(self.tmp / "outside.txt"), "linked.txt", "old.png", ".hidden.txt"):
            with self.subTest(name=name):
                bad = copy.deepcopy(self.data)
                bad["decisions"][1]["attachments"]["files"][0]["file"] = name
                errors = spec_mod.validate_spec(bad, self.root)
                self.assertTrue(any("attachments file 1" in err for err in errors), errors)

    def test_only_a_diff_decision_declares_attachments_with_unique_ids(self):
        bad = copy.deepcopy(self.data)
        bad["decisions"][0]["attachments"] = bad["decisions"][1]["attachments"]
        bad["decisions"][1]["attachments"]["files"][1]["id"] = "policy"
        errors = "\n".join(spec_mod.validate_spec(bad, self.root))
        self.assertIn("only a diff decision can declare attachments", errors)
        self.assertIn("attachments file 2: use a unique id", errors)

    def test_a_file_swapped_for_a_symlink_after_the_path_check_is_refused_when_read(self):
        checked = attachments._file

        def swap_after_check(folder, name):
            path = checked(folder, name)
            if name == "policy.txt":
                path.unlink()
                path.symlink_to(self.tmp / "outside.txt")
            return path

        with mock.patch.object(attachments, "_file", swap_after_check), \
                self.assertRaisesRegex(OSError, r"^attachment policy\.txt is reached through a symlink"):
            attachments.snapshot(self.spec)
        self.assertTrue((self.root / "policy.txt").is_symlink())

    def test_text_names_each_attachment_by_its_label_not_its_file(self):
        text = deck_text(self.spec)
        for _, label, name, _, _ in FILES:
            self.assertIn(f"[Attachment, opens from the slide] {label}", text)
            self.assertNotIn(name, text)

    def test_the_stamp_names_an_attachment_changed_after_a_clean_check(self):
        stamp.write_stamp(self.spec, stamp.digest(self.spec))
        self.assertEqual(stamp.stamp_problem(self.spec), "")
        (self.root / "grid.html").write_text("<p>Different grid</p>", encoding="utf-8")
        problem = stamp.stamp_problem(self.spec)
        self.assertIn("attachment changed", problem)
        self.assertIn("grid.html", problem)

    def test_a_page_open_across_a_restart_keeps_working_links_until_the_file_changes(self):
        def served(spec, ledger):
            srv = server.make_server(spec, ledger, "127.0.0.1", 0)
            srv.RequestHandlerClass = QuietHandler
            threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
            self.addCleanup(server.remove_own_state, ledger)
            self.addCleanup(srv.server_close)
            self.addCleanup(srv.shutdown)
            return srv

        ledger = self.root / "ledger.jsonl"
        first = served(self.spec, ledger)
        href = HREF.findall(slide(get(first.url)[0].decode(), "D2"))[0]   # the page the owner keeps open
        first.shutdown()
        second = served(self.spec, ledger)                                 # serve again: the same bytes
        self.assertEqual(get(second.url.rstrip("/") + href)[0], FILES[0][4])
        self.assertEqual(sorted(p.name for p in self.root.iterdir() if "ledger" in p.name),
                         ["ledger.server.json"])                           # no key or other sidecar file
        (self.root / "policy.txt").write_text("Changed since the page was drawn", encoding="utf-8")
        third = served(self.load(), self.root / "other.jsonl")
        with self.assertRaises(urllib.error.HTTPError) as caught:          # the old link: never other words
            get(third.url.rstrip("/") + href)
        self.assertEqual(caught.exception.code, 404)

    def test_a_setup_failure_after_binding_leaves_no_port_bound(self):
        (self.root / "file").write_text("not a folder", encoding="utf-8")
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        kept = None
        try:
            server.make_server(self.spec, self.root / "file" / "ledger.jsonl", "127.0.0.1", port)
        except OSError as exc:
            kept = exc                  # its traceback keeps the half-made server alive, as a caller's handler would
        self.assertIsNotNone(kept)
        with socket.socket() as again:
            again.bind(("127.0.0.1", port))                                 # free again: nothing kept it

    def test_the_checks_own_probe_never_goes_through_a_proxy(self):
        served = check._Served(self.spec)
        with served as base, mock.patch.dict(os.environ, {"http_proxy": "http://127.0.0.1:9", "HTTP_PROXY":
                                                          "http://127.0.0.1:9", "no_proxy": "", "NO_PROXY": ""}):
            self.assertEqual(served.attachment_problems(base), [])

    def test_a_change_during_the_check_names_attachments_as_a_cause(self):
        self.assertIn("attachment", stamp.CHANGED)


if __name__ == "__main__":
    unittest.main()
