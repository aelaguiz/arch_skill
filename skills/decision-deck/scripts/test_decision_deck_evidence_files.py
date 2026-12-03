"""How a file under the spec's folder is opened (decision_deck_evidence_files.open_under).

A folder on the way is opened for search only (O_SEARCH, else Linux's O_PATH), so a folder this user may pass
through but not list does not stop the walk, and the file comes back open for an ordinary read. A folder on the way
that is a symlink is refused by name, and a ".." part is refused before anything is opened.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import decision_deck_evidence_files as ef  # noqa: E402


class OpenUnderTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "deck"
        (self.root / "a").mkdir(parents=True)
        (self.root / "a" / "f.txt").write_bytes(b"inside\n")
        (self.root.parent / "secret.txt").write_bytes(b"outside\n")

    def test_the_file_comes_back_open_for_reading_through_a_folder_that_cannot_be_listed(self):
        for folder in (self.root.parent, self.root / "a"):           # above the spec's folder, and below it
            with self.subTest(folder=str(folder)):
                folder.chmod(0o111)
                self.addCleanup(folder.chmod, 0o755)
                with os.fdopen(ef.open_under(self.root, "a/f.txt", "clip"), "rb") as fh:
                    self.assertEqual(fh.read(), b"inside\n")
                folder.chmod(0o755)

    def test_a_folder_on_the_way_that_is_a_symlink_is_refused_by_name(self):
        (self.root / "b").symlink_to(self.root / "a", target_is_directory=True)
        with self.assertRaises(ef.PathError) as caught:
            ef.open_under(self.root, "b/f.txt", "clip")
        self.assertEqual(caught.exception.why, "is reached through a symlink (b); name the file by its real path")

    def test_a_dot_dot_part_is_refused_before_anything_is_opened(self):
        for rel in ("../secret.txt", "a/../../secret.txt", ".."):
            with self.subTest(rel=rel), self.assertRaises(ef.PathError) as caught:
                ef.open_under(self.root, rel, "clip")
            self.assertIn("leaves the spec's folder (..)", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
