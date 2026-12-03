"""A picture slide's views show the same options: one picture per view in every column, and named views.

When any picture column (Ours, an option's images, the references) holds more than one picture, every column holds
the same number N, one per view, and the evidence names exactly N different, non-empty views; the error names the
slide, the column and both counts. A references title that reads as an option is refused. A column is headed by its
option's label (the words on its answer button) and keeps the option id. The page no longer repeats a shorter
column's last picture, `text` names each view beside its columns, and the spec reference carries the rule.
"""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import decision_deck_spec as spec_mod  # noqa: E402
from decision_deck_text import evidence_lines  # noqa: E402
from test_decision_deck_spec import TempDirCase, spec_dict  # noqa: E402

TOOL = Path(__file__).resolve().parent / "decision_deck.py"
REFS3 = [{"image": "img/a.svg", "caption": "Today's hero"}, {"image": "img/b.svg"},
         {"image": "img/a.svg", "caption": "Today's footer"}]


def three_views(views=("Desktop", "Tablet", "Phone"), refs=2) -> dict:
    """D1 with three pictures per option and `refs` pictures of today's site."""
    data = copy.deepcopy(spec_dict())
    dec = data["decisions"][0]
    dec["evidence"] = {"kind": "images", "references": REFS3[:refs], "references_title": "Today's site"}
    if views is not None:
        dec["evidence"]["views"] = list(views)
    for o in dec["options"]:
        o["images"] = ["img/a.svg", "img/b.svg", "img/a.svg"]
    return data


class ViewsTest(TempDirCase):
    def errors(self, data) -> str:
        return "\n".join(spec_mod.validate_spec(data, self.spec_path.parent))

    def first(self, data) -> dict:
        self.spec_path.write_text(json.dumps(data), encoding="utf-8")
        return spec_mod.evidence_of(self.load()["decisions"][0])

    def test_a_column_with_fewer_pictures_than_the_rest_is_refused_naming_slide_column_and_counts(self):
        for refs in (2, 1):
            with self.subTest(refs=refs):
                many = "s" if refs != 1 else ""
                self.assertIn(f'decision D1 ("Hero"): references "Today\'s site" has {refs} picture{many} but option '
                              '"Split" has 3; every picture column needs exactly 3, one per view, so no picture is '
                              'ever shown twice', self.errors(three_views(refs=refs)))

    def test_a_short_ours_or_option_column_is_named_by_ours_or_its_label(self):
        data = three_views(refs=3)
        data["decisions"][0]["evidence"]["shared"] = [{"image": "img/a.svg"}]
        data["decisions"][0]["options"][1]["images"] = ["img/b.svg", "img/a.svg"]
        msg = self.errors(data)
        self.assertIn('decision D1 ("Hero"): Ours has 1 picture but option "Split" has 3;', msg)
        self.assertIn('decision D1 ("Hero"): option "Banner" has 2 pictures but option "Split" has 3;', msg)

    def test_n_pictures_in_every_column_is_accepted(self):
        ev = self.first(three_views(refs=3))
        self.assertEqual([len(c["figs"]) for c in ev["columns"]], [3, 3, 3])
        self.assertEqual(ev["views"], ["Desktop", "Tablet", "Phone"])

    def test_n_over_one_needs_exactly_n_different_named_views(self):
        for views, got in [(None, "it has none"), (["Close", "Wall"], 'it has ["Close", "Wall"]'),
                           (["Close", "", "Wall"], 'it has ["Close", "", "Wall"]'),
                           (["Close", "  ", "Wall"], 'it has ["Close", "  ", "Wall"]'),
                           (["Close", "Wall", "close"], 'it has ["Close", "Wall", "close"]'),
                           (["Close", "Wall", "Far", "Top"], 'it has ["Close", "Wall", "Far", "Top"]')]:
            with self.subTest(views=views):
                self.assertIn('decision D1: the picture columns hold 3 pictures, one per view, so the evidence needs '
                              f'"views": exactly 3 different, non-empty labels, in picture order ({got}). '
                              f'{spec_mod.VIEW_RULE}', self.errors(three_views(views, refs=3)))

    def test_a_decision_with_no_evidence_key_and_several_pictures_is_told_to_add_its_views(self):
        data = three_views(refs=0)
        del data["decisions"][0]["evidence"]
        self.assertIn('it has none: add "evidence": {"kind": "images", "views": [...]}', self.errors(data))

    def test_one_picture_per_column_needs_no_views(self):
        self.assertEqual(self.first(spec_dict())["views"], [])

    def test_a_column_is_headed_by_its_answer_buttons_words_and_keeps_its_id(self):
        split, banner = self.first(spec_dict())["columns"]
        self.assertEqual((split["tag"], split["caption"], split["option"]), ("Split", "Side by side", "split"))
        data = copy.deepcopy(spec_dict())
        del data["decisions"][0]["options"][1]["caption"]
        banner = self.first(data)["columns"][1]
        self.assertEqual((banner["tag"], banner["caption"], banner["option"]), ("Banner", "", "banner"))

    def test_a_references_title_that_reads_as_an_option_is_refused(self):
        for title in ("SPLIT", "banner", " Split "):
            with self.subTest(title=title):
                data = three_views(refs=3)
                data["decisions"][0]["evidence"]["references_title"] = title
                msg = self.errors(data)
                self.assertIn(f'decision D1: the references title "{title}" reads as option ', msg)
                self.assertIn("name what the references are, never an option's id or label", msg)

    def test_the_text_names_each_view_beside_its_columns(self):
        data = three_views(refs=3)
        data["decisions"][0]["evidence"]["shared"] = [{"image": "img/a.svg", "caption": "Header"},
                                                      {"image": "img/b.svg"},
                                                      {"image": "img/a.svg", "caption": "Footer"}]
        self.spec_path.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(evidence_lines(self.load()["decisions"][0]), [
            "[Evidence: pictures in columns; tabs: Desktop / Tablet / Phone]",
            "Column Ours (3 pictures, one per view): view Desktop: Header; view Phone: Footer",
            "Column Split: Side by side (3 pictures, one per view)",
            "Column Banner: Full width (3 pictures, one per view)",
            "Column Today's site (3 pictures, one per view): view Desktop: Today's hero; view Phone: Today's footer"])

    def test_the_page_no_longer_repeats_a_shorter_columns_last_picture(self):
        from decision_deck_links import PICTURES
        self.assertIn("function figOf(it, k) { return it.columns[k].figs[S.ui[it.id].view]; }", PICTURES)

    def test_options_that_are_not_a_list_are_a_spec_error_not_a_crash(self):
        for value in (1, True, "split"):
            with self.subTest(value=value):
                data = copy.deepcopy(spec_dict())
                data["decisions"][0]["options"] = value
                self.spec_path.write_text(json.dumps(data), encoding="utf-8")
                with self.assertRaises(spec_mod.SpecError):
                    self.load()

    def test_help_carries_the_rule(self):
        out = subprocess.run([sys.executable, str(TOOL), "reference", "spec"], capture_output=True, text=True,
                             check=True).stdout
        self.assertIn(spec_mod.VIEW_RULE, " ".join(out.split()))


if __name__ == "__main__":
    unittest.main()
