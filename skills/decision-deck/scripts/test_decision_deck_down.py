"""A deck whose server stopped answering says so on the page, and a server restarted on the same port takes the
answer the page kept (decision_deck_down_js.py, the S.down branch of pump() in decision_deck_sync.py).

In headless Chromium at desktop size: the server is killed, an answer shows "Not saved, retrying", then "server not
answering" with what to do on its slide and in a notice over the header bar (a click hides the notice); a Done click
queued behind it says the same on the closing slide; the server restarted with the same spec, ledger and port records
the kept answer and the notice goes. Only where Python Playwright and its Chromium are installed.
"""
import importlib.util
import os
import signal
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import decision_deck_ledger as lg  # noqa: E402
from decision_deck_detach import FOREGROUND_ENV  # noqa: E402
from test_decision_deck_spec import TempDirCase  # noqa: E402

TOOL = Path(__file__).resolve().parent / "decision_deck.py"
FAST = "window.__deckT = { retry: [200, 400, 800], deadline: 1500 };"
CLOSING = 5                       # the four-decision spec's closing slide


@unittest.skipUnless(importlib.util.find_spec("playwright"), "Python Playwright is not installed")
class DownTest(TempDirCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright
        cls.pw = sync_playwright().start()
        try:
            cls.browser = cls.pw.chromium.launch()
        except Exception as exc:  # noqa: BLE001
            cls.pw.stop()
            raise unittest.SkipTest(f"Playwright's Chromium is not installed: {exc}")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def setUp(self):
        super().setUp()
        self.ledger = self.spec_path.parent / "ledger.jsonl"
        self.procs = []
        self.addCleanup(self.stop)
        self.url = self.start()
        self.pg = self.browser.new_page(viewport={"width": 1440, "height": 900})
        self.addCleanup(self.pg.close)
        self.pg.add_init_script(FAST)
        self.pg.goto(self.url, wait_until="load")

    def start(self, port="0"):
        proc = subprocess.Popen([sys.executable, str(TOOL), "serve", "--spec", str(self.spec_path), "--ledger",
                                 str(self.ledger), "--port", port], stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, env=dict(os.environ, **{FOREGROUND_ENV: "1"}))
        self.procs.append(proc)
        line = proc.stdout.readline()
        self.assertTrue(line.startswith("URL "), line)
        return line.split()[1]

    def stop(self):
        for proc in self.procs:
            if proc.poll() is None:
                proc.kill()
            proc.wait(5)

    def kill_server(self):
        self.procs[-1].send_signal(signal.SIGKILL)
        self.procs[-1].wait(5)

    def status(self, i):
        return self.pg.text_content(f"#sl-{i} .status") or ""

    def wait_status(self, i, text, timeout=8000):
        self.pg.wait_for_function(f"document.querySelector('#sl-{i} .status').textContent.includes({text!r})",
                                  timeout=timeout)

    def test_an_answer_with_the_server_gone_says_what_to_do_and_lands_after_a_restart(self):
        self.kill_server()
        self.pg.click('.dot[data-goto="2"]')
        self.pg.click('#sl-2 [data-choose="D2|yes"]')
        self.wait_status(2, "Not saved, retrying")
        self.wait_status(2, "server not answering")                 # no answer twice: the server is gone
        self.assertIn("Ask the session that sent this deck", self.status(2))
        self.assertIn("server is not answering", self.pg.inner_text("#down"))   # over the bar, on any slide
        self.pg.click("#down")                                       # it covers the dots: a click hides it
        self.assertEqual(self.pg.locator("#down").count(), 0)
        self.start(self.url.rstrip("/").rsplit(":", 1)[1])          # the same spec, ledger and port
        self.wait_status(2, "Recorded", timeout=20000)
        self.assertEqual(self.pg.locator("#down").count(), 0)
        picks = lg.current_picks(self.load(), lg.read_records(self.ledger))
        self.assertEqual(picks["D2"]["option_id"], "yes")

    def test_a_pick_and_a_comment_unsent_on_one_slide_show_one_notice(self):
        self.kill_server()
        self.pg.click('.dot[data-goto="2"]')
        self.pg.click('#sl-2 [data-choose="D2|yes"]')
        self.pg.fill("#sl-2 textarea", "Say one day, not 24 hours")
        self.pg.click("#sl-2 .title")                                # leave the box: the comment queues too
        self.wait_status(2, "server not answering")
        self.pg.wait_for_function("!document.querySelector('#sl-2 .status').textContent.includes('after a pause')",
                                  timeout=8000)
        self.assertEqual(self.status(2).count("Not saved: server not answering"), 1, self.status(2))

    def test_done_with_the_server_gone_says_what_to_do(self):
        self.kill_server()
        self.pg.click('.dot[data-goto="2"]')
        self.pg.click('#sl-2 [data-choose="D2|yes"]')             # an answer first, so Done waits behind it
        self.pg.click(f'.dot[data-goto="{CLOSING}"]')
        self.pg.click("#done-btn")
        self.wait_status(CLOSING, "server not answering")
        self.assertIn("restart its server", self.status(CLOSING))


if __name__ == "__main__":
    unittest.main()
