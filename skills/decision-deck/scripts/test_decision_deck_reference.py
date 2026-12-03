"""The short --help, `decision_deck.py reference [section]`, `decision_deck_check.py --codes` and `text`'s TEXT_SHA256.

--help is a short summary that names each reference section; `reference` prints the full reference, and each section
is that text cut at its own heading, so together they hold it all, unchanged. The checker's --help leaves the problem
kinds to --codes, which needs no --spec; --help with --codes still prints the help, and a bad flag is a usage error.
`text --out` prints the SHA-256 of exactly the text it wrote, unchanged by a layout-only edit and changed by a word.
"""
import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import decision_deck_check_help as check_help  # noqa: E402
import decision_deck_reference as reference  # noqa: E402
from decision_deck_help import HELP  # noqa: E402
from test_decision_deck_spec import TempDirCase  # noqa: E402

HERE = Path(__file__).resolve().parent
TOOL, CHECK = HERE / "decision_deck.py", HERE / "decision_deck_check.py"


def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, timeout=60)


class ReferenceTest(unittest.TestCase):
    def test_help_is_short_and_names_every_section(self):
        out = run(TOOL, "--help")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertLess(len(out.stdout), len(HELP) // 4)
        for name in reference.HEADS:
            self.assertIn(f"decision_deck.py reference {name}", out.stdout)
        self.assertNotIn("Ledger records (", out.stdout)

    def test_the_sections_together_are_the_whole_reference_unchanged(self):
        self.assertEqual(run(TOOL, "reference").stdout, HELP + "\n")
        parts = sorted((reference.section(n) for n in reference.HEADS), key=HELP.index)
        self.assertEqual(" ".join(" ".join(parts).split()), " ".join(HELP[HELP.index("Subcommands:"):].split()))
        for name, head in reference.HEADS.items():
            with self.subTest(name):
                out = run(TOOL, "reference", name)
                self.assertEqual(out.returncode, 0, out.stderr)
                self.assertTrue(out.stdout.startswith(head))
                self.assertEqual(sum(h in out.stdout for h in reference.HEADS.values()), 1)

    def test_an_unknown_section_is_a_usage_error(self):
        out = run(TOOL, "reference", "nope")
        self.assertEqual(out.returncode, 2)
        self.assertIn("invalid choice", out.stderr)


class CheckCodesTest(unittest.TestCase):
    def test_help_leaves_the_kinds_to_codes(self):
        out = run(CHECK, "--help")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("--codes", out.stdout)
        self.assertNotIn("CLIPPED   content hidden", out.stdout)
        self.assertIn("Exit 0 clean", out.stdout)

    def test_codes_prints_every_kind_without_a_spec(self):
        out = run(CHECK, "--codes")
        self.assertEqual((out.returncode, out.stdout), (0, check_help.CODES + "\n"))
        for kind in ("CLIPPED", "SIDEWAYS", "MIDWORD", "OFFCENTRE", "VIDEO", "DEADLINK", "REPEAT", "PNGS"):
            self.assertIn(kind, out.stdout)
        self.assertEqual(" ".join((check_help.SHORT + check_help.CODES).split()).count("The stamp:"), 1)

    def test_help_wins_over_codes_and_a_bad_flag_or_no_spec_is_a_usage_error(self):
        out = run(CHECK, "--help", "--codes")
        self.assertEqual(out.returncode, 0)
        self.assertTrue(out.stdout.startswith("usage: decision_deck_check.py"))
        for args in (["--bogus"], []):
            with self.subTest(args):
                out = run(CHECK, *args)
                self.assertEqual(out.returncode, 2)
                self.assertIn("error:", out.stderr)


class TextHashTest(TempDirCase):
    def text(self):
        out = run(TOOL, "text", "--spec", self.spec_path, "--out", self.tmp / "deck-text.txt")
        self.assertEqual(out.returncode, 0, out.stderr)
        head, sha = out.stdout.splitlines()
        self.assertTrue(head.startswith("TEXT "))
        self.assertTrue(sha.startswith("TEXT_SHA256 "))
        return sha.split()[1]

    def test_text_without_out_prints_the_hash_on_stderr_and_only_the_text_on_stdout(self):
        out = run(TOOL, "text", "--spec", self.spec_path)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stderr, f"TEXT_SHA256 {hashlib.sha256(out.stdout.encode()).hexdigest()}\n")
        self.assertEqual(self.text(), out.stderr.split()[1])

    def test_the_hash_is_the_texts_and_follows_the_words_only(self):
        first = self.text()
        self.assertEqual(first, hashlib.sha256((self.tmp / "deck-text.txt").read_bytes()).hexdigest())
        data = json.loads(self.spec_path.read_text())
        data["decisions"][0]["evidence"]["density"] = 2                 # a layout-only edit
        self.spec_path.write_text(json.dumps(data))
        self.assertEqual(self.text(), first)
        data["decisions"][0]["question"] = "Which hero layout for launch?"
        self.spec_path.write_text(json.dumps(data))
        self.assertNotEqual(self.text(), first)


if __name__ == "__main__":
    unittest.main()
