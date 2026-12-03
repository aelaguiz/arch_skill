"""Moving through a deck by key and by answer, in headless Chromium at desktop (1440x900) and phone (390x844) size.

Every answer is recorded and then the next slide follows, an answer that asks for a comment (`ask_note`) included:
that one shows a prompt to comment and waits T.noteAdvance before moving on, unless the person opens the comment box
(click, tap or C) or types, which holds the slide. The answer never puts the focus in the box, so the arrow keys keep
moving between slides. A phone scroll to another slide drops a pending advance, so a swipe is never pulled back.
Only where Python Playwright and its Chromium are installed.
"""
import importlib.util
import json
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import decision_deck_ledger as lg  # noqa: E402
import decision_deck_server as server  # noqa: E402
import decision_deck_spec as spec_mod  # noqa: E402
from test_decision_deck_server import QuietHandler  # noqa: E402

SIZES = {"desktop": (1440, 900), "phone": (390, 844)}
SHORT = "window.__deckT = { noteAdvance: 700 };"
SLOW = "window.__deckT = { noteAdvance: 600000 };"


def three_decisions() -> dict:
    options = [{"id": "yes", "label": "Yes, ship it", "key": "y"},
               {"id": "no", "label": "Needs change", "key": "n", "ask_note": True}]
    return {"title": "Advance round", "decisions": [
        {"id": f"D{k}", "title": f"Step {k}", "question": f"Ship step {k}?",
         "recommendation": {"option": "yes", "why": "It is ready."},
         "evidence": {"kind": "table", "columns": ["Part", "State"], "rows": [["Build", "Green"], ["Docs", "Done"]]},
         "options": options} for k in (1, 2, 3)]}


def wait_for(pred, timeout=5.0) -> bool:
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if pred():
            return True
        time.sleep(0.05)
    return pred()


@unittest.skipUnless(importlib.util.find_spec("playwright"), "Python Playwright is not installed")
class AdvanceTest(unittest.TestCase):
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
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        (root / "deck.json").write_text(json.dumps(three_decisions()), encoding="utf-8")
        self.ledger = root / "ledger.jsonl"
        self.srv = server.make_server(spec_mod.load_spec(root / "deck.json"), self.ledger, "127.0.0.1", 0,
                                      grace_s=600, max_s=600)
        self.srv.RequestHandlerClass = QuietHandler
        threading.Thread(target=self.srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
        self.addCleanup(self.stop)

    def stop(self):
        self.srv.finished.set()
        self.srv.shutdown()
        self.srv.server_close()
        server.remove_own_state(self.ledger)

    def open_at(self, size, path, init=None):
        pg = self.browser.new_page(viewport={"width": SIZES[size][0], "height": SIZES[size][1]})
        self.addCleanup(pg.close)
        if init:
            pg.add_init_script(init)
        pg.goto(self.srv.url.rstrip("/") + path, wait_until="load")
        return pg

    def picks(self):
        return [r for r in lg.read_records(self.ledger) if r.get("kind") == "pick"]

    @staticmethod
    def at(pg, path, timeout=5000):
        pg.wait_for_function(f"location.pathname === '{path}'", timeout=timeout)

    def test_arrow_keys_move_one_slide_each_way(self):
        for size in SIZES:
            with self.subTest(size):
                pg = self.open_at(size, "/")
                for key, path in (("ArrowRight", "/d/1"), ("ArrowRight", "/d/2"), ("ArrowLeft", "/d/1"),
                                  ("ArrowLeft", "/")):
                    pg.keyboard.press(key)
                    self.at(pg, path)

    def test_a_click_records_one_pick_then_shows_the_next_slide(self):
        for n, size in enumerate(SIZES, 1):
            with self.subTest(size):
                pg = self.open_at(size, "/d/1")
                pg.click('#sl-1 [data-choose="D1|yes"]')
                self.at(pg, "/d/2")
                self.assertEqual(pg.evaluate("document.querySelector('.slide.current').dataset.i"), "2")
                self.assertTrue(wait_for(lambda: len(self.picks()) == n))

    def test_a_comment_asking_answer_keeps_focus_off_the_box_and_moves_on(self):
        for size in SIZES:
            with self.subTest(size):
                pg = self.open_at(size, "/d/1", SLOW)
                before = len(self.picks())
                pg.click('#sl-1 [data-choose="D1|no"]')
                self.assertTrue(wait_for(lambda: len(self.picks()) == before + 1))
                self.assertEqual(self.picks()[-1]["option_id"], "no")
                self.assertNotEqual(pg.evaluate("document.activeElement.tagName"), "TEXTAREA")
                pg.wait_for_function("document.querySelector('#sl-1 .status').textContent.includes('Recorded')")
                self.assertIn("Say what should change", pg.text_content("#sl-1 .status"))  # the redraw keeps it
                pg.keyboard.press("ArrowRight")                      # no wait for the slow advance
                self.at(pg, "/d/2", timeout=2000)
                alone = self.open_at(size, "/d/2", SHORT)          # left alone, it moves on by itself
                alone.click('#sl-2 [data-choose="D2|no"]')
                self.at(alone, "/d/3", timeout=4000)

    def test_an_answer_on_another_slide_clears_the_first_slides_comment_prompt(self):
        pg = self.open_at("phone", "/d/1", SLOW)                    # stacked: both slides' buttons are on the page
        pg.click('#sl-1 [data-choose="D1|no"]')
        pg.wait_for_function("document.querySelector('#sl-1 .status').textContent.includes('Say what should change')")
        left = pg.evaluate("""() => { document.querySelector('#sl-2 [data-choose="D2|yes"]').click();   // no scroll
          return document.querySelector('#sl-1 .status').textContent; }""")       # read at once, before any redraw
        self.assertNotIn("Say what should change", left)

    def test_opening_the_comment_box_holds_the_slide_and_arrows_stay_in_the_text(self):
        for size in SIZES:
            with self.subTest(size):
                pg = self.open_at(size, "/d/1", SHORT)
                pg.click('#sl-1 [data-choose="D1|no"]')
                self.assertNotEqual(pg.evaluate("document.activeElement.id"), "c-D1")  # the answer did not open it
                pg.click("#c-D1")
                pg.wait_for_timeout(1400)                            # twice the advance's time
                self.assertEqual(pg.evaluate("location.pathname"), "/d/1")
                self.assertNotIn("Next slide", pg.text_content("#sl-1 .status"))  # held: prompt and bar are gone
                pg.keyboard.type("Make it blue")
                pg.keyboard.press("ArrowRight")
                pg.wait_for_timeout(300)
                self.assertEqual(pg.evaluate("location.pathname"), "/d/1")

    def test_c_holds_the_slide(self):
        pg = self.open_at("desktop", "/d/1", SHORT)
        pg.click('#sl-1 [data-choose="D1|no"]')
        pg.keyboard.press("c")
        pg.wait_for_timeout(1400)
        self.assertEqual(pg.evaluate("location.pathname"), "/d/1")
        self.assertEqual(pg.evaluate("document.activeElement.id"), "c-D1")

    def test_an_answer_on_the_last_decision_shows_the_summary(self):
        for size in SIZES:
            with self.subTest(size):
                pg = self.open_at(size, "/d/3")
                pg.click('#sl-3 [data-choose="D3|yes"]')
                self.at(pg, "/summary")

    def test_a_phone_scroll_past_the_next_slide_is_not_pulled_back(self):
        pg = self.open_at("phone", "/d/1", SHORT)
        pg.click('#sl-1 [data-choose="D1|no"]')
        pg.evaluate("document.querySelector('#sl-3').scrollIntoView()")   # a swipe on before the advance is due
        self.at(pg, "/d/3")
        pg.wait_for_timeout(1400)
        self.assertEqual(pg.evaluate("location.pathname"), "/d/3")


if __name__ == "__main__":
    unittest.main()
