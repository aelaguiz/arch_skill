"""A desktop table measures its columns inside its box's padding, and the checker names a box that scrolls sideways
while its content would fit (SIDEWAYS, decision_deck_check_fit.py).

The deck's table box has no padding today, so the test gives it 12 px a side. The column widths the page measures
(decision_deck_steady_js.py) must use the room inside that padding: measured on the box's clientWidth (padding
included), the measured layout never fits and the table falls back to the browser's own widths. SIDEWAYS: a table
shifted 16 px right scrolls its box sideways while it would fit, and is named; a table that really is too wide still
scrolls sideways in its one box and is not; neither is a box that lays its children out in one flex row too wide for
it. The measure itself sums a flex row's children, reads a picture that is a direct child at its real size and skips
a grid. Only where Python Playwright and its Chromium are installed.
"""
import copy
import importlib.util
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import decision_deck_render as render  # noqa: E402
import decision_deck_server as server  # noqa: E402
import decision_deck_spec as spec_mod  # noqa: E402
from test_decision_deck_server import QuietHandler  # noqa: E402
from test_decision_deck_spec import make_spec_dir, spec_dict  # noqa: E402

DESKTOP = "\n@media (min-width: 900px) and (orientation: landscape) { %s }\n"
PADDED = DESKTOP % ".tbl { padding: 0 12px; }"
SHIFTED = DESKTOP % ".tbl > table { position: relative; left: 16px; }"
FIXED = "const bs = getComputedStyle(box), W = box.clientWidth - parseFloat(bs.paddingLeft) - parseFloat(bs.paddingRight);"
EARLIER = "const W = box.clientWidth;"
ROW = DESKTOP % (".tx .lines { display: flex; overflow-x: auto; } "
                ".tx .lines > * { flex: none; white-space: nowrap; margin: 0 8px; }")
LONG = ("Exchanges only on the day of purchase, with the receipt and the card used to pay at the till.",
        "Exchanges or refunds within one day of purchase, with the receipt and the card used to pay for it at the till "
        "today.")
SVG300 = ("data:image/svg+xml," "%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='20'%3E%3C/svg%3E")
BOXES = f"""<style>.b {{ width: 200px; overflow-x: auto; }} .row {{ display: flex; }} .row > div {{ flex: none; min-width: 150px; }}
  .grid {{ display: grid; grid-template-columns: 150px 150px; }}</style>
<div class="b row" id="row"><div></div><div></div></div>
<div class="b" id="pic"><img src="{SVG300}"></div>
<div class="b grid" id="grid"><div>a</div><div>b</div></div>"""
TABLE = """() => { const b = document.querySelector('#sl-1 .tbl'), t = b.querySelector('table');
  return { steady: t.classList.contains('steady'), sw: b.scrollWidth, cw: b.clientWidth }; }"""


def table_spec(base: Path, columns: int = 0) -> dict:
    """The shared spec's table decision alone, with a long plain-text column so the measured widths fill the box;
    `columns` more one-word columns make it too wide for any layout."""
    data = copy.deepcopy(spec_dict())
    dec = data["decisions"][3]
    ev = dec["evidence"]
    ev["columns"] += ["Notes"] + [f"Column{k}" for k in range(columns)]
    for row in ev["rows"]:
        row += ["Covers the morning rush and the school run, with the bread out of the oven by seven"]
        row += [f"Value{k}" for k in range(columns)]
    data["decisions"] = [dec]
    return spec_mod.load_spec(make_spec_dir(base, data))


@unittest.skipUnless(importlib.util.find_spec("playwright"), "Python Playwright is not installed")
class SidewaysTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import decision_deck_check as check
        from playwright.sync_api import sync_playwright
        try:
            with sync_playwright() as p:
                p.chromium.launch().close()
        except Exception as exc:  # noqa: BLE001
            raise unittest.SkipTest(f"Playwright's Chromium is not installed: {exc}")
        cls.check, cls.settle = staticmethod(check.check), check.SETTLE
        cls.desktop = {"desktop": check.SIZES["desktop"]}

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()

    @staticmethod
    def with_css(extra):
        real = render.page_css
        return mock.patch.object(render, "page_css", lambda: real() + extra)

    def table_at_desktop(self, spec) -> dict:
        from playwright.sync_api import sync_playwright
        srv = server.make_server(spec, self.tmp / "ledger.jsonl", "127.0.0.1", 0)
        srv.RequestHandlerClass = QuietHandler
        threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(ignore_default_args=["--hide-scrollbars"])
                try:
                    pg = browser.new_page(viewport={"width": 1440, "height": 900})
                    pg.goto(srv.url + "d/1", wait_until="load")
                    pg.evaluate(self.settle, [1, False])
                    return pg.evaluate(TABLE)
                finally:
                    browser.close()
        finally:
            srv.finished.set()
            srv.shutdown()
            srv.server_close()
            server.remove_own_state(self.tmp / "ledger.jsonl")

    @staticmethod
    def sideways(problems):
        return [p for p in problems if p.startswith("SIDEWAYS ")]

    def test_a_padded_box_keeps_the_measured_table_layout(self):
        spec = table_spec(self.tmp)
        with self.with_css(PADDED):
            got = self.table_at_desktop(spec)
            self.assertEqual((got["steady"], got["sw"]), (True, got["cw"]), got)
            with mock.patch.object(render, "SCRIPT", render.SCRIPT.replace(FIXED, EARLIER)):
                self.assertFalse(self.table_at_desktop(spec)["steady"])    # measured on the padding too: lost
            problems = self.check(spec, sizes=self.desktop)
        self.assertEqual(self.sideways(problems), [], "\n".join(problems))

    def test_the_checker_names_a_box_that_scrolls_sideways_while_its_content_fits(self):
        with self.with_css(SHIFTED):
            lines = self.sideways(self.check(table_spec(self.tmp), sizes=self.desktop))
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("SIDEWAYS /d/1 1440 "), lines)
        self.assertIn("while its content fits", lines[0])
        self.assertTrue(lines[0].split(":")[0].endswith(".tbl"), lines)

    def test_a_table_that_really_is_too_wide_scrolls_in_its_one_box_and_is_not_named(self):
        spec = table_spec(self.tmp, columns=30)
        got = self.table_at_desktop(spec)
        self.assertGreater(got["sw"], got["cw"] + 100, got)              # scrolls sideways, not cut or squeezed
        problems = self.check(spec, sizes=self.desktop)
        self.assertEqual(self.sideways(problems), [], problems)
        self.assertEqual([p for p in problems if p.startswith(("CLIPPED", "SCROLLS"))], [], problems)

    def test_a_flex_row_too_wide_for_its_box_is_not_named(self):
        data = copy.deepcopy(spec_dict())
        dec = data["decisions"][1]
        dec["evidence"] = {"kind": "diff", "before": LONG[0], "after": LONG[1]}
        data["decisions"] = [dec]
        with self.with_css(ROW):
            problems = self.check(spec_mod.load_spec(make_spec_dir(self.tmp, data)), sizes=self.desktop)
        self.assertEqual(self.sideways(problems), [], problems)

    def test_the_measure_sums_a_row_reads_a_direct_picture_and_skips_a_grid(self):
        from playwright.sync_api import sync_playwright
        from decision_deck_check_fit import PROBE
        start = PROBE.index("const narrowest = (box) => {")
        body = PROBE[start:PROBE.index("\n  };\n", start) + 5]
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                pg = browser.new_page()
                pg.set_content(BOXES, wait_until="load")
                got = pg.evaluate(f"""() => {{ {body}
                  return ['row', 'pic', 'grid'].map((id) => narrowest(document.getElementById(id))); }}""")
            finally:
                browser.close()
        self.assertEqual(got, [300, 300, None])


if __name__ == "__main__":
    unittest.main()
