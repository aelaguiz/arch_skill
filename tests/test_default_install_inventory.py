import os
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SKILLS = {
    "agent-history",
    "agent-watcher",
    "cf-share",
    "deck-authoring",
    "figma-best-practices",
    "fresh-consult",
    "herdr-helper",
    "intuition-building",
    "model-routing",
    "pr-authoring",
    "pr-review-followthrough",
    "prompt-authoring",
    "readable-reports",
    "skill-authoring",
    "spreadsheet-formatting",
}
GEMINI_SKILLS = DEFAULT_SKILLS - {"pr-review-followthrough"}
RUNTIME_ROOTS = {
    ".agents/skills": DEFAULT_SKILLS,
    ".codex/skills": set(),
    ".claude/skills": DEFAULT_SKILLS,
    ".gemini/skills": GEMINI_SKILLS,
    ".gemini/config/skills": GEMINI_SKILLS,
    ".hermes/skills/arch_skill": DEFAULT_SKILLS,
    ".hermes/profiles/work/skills/arch_skill": DEFAULT_SKILLS,
}
RETIRED_SKILLS = (
    "arch-loop", "arch-step", "code-review", "disk-cleanup", "thermo-nuclear-code-quality-review"
)


def run_make(home: Path, target: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["make", target],
        cwd=REPO_ROOT,
        env={**os.environ, "HOME": str(home)},
        capture_output=True,
        text=True,
        timeout=30,
    )


class DefaultInstallInventoryTests(unittest.TestCase):
    def assert_install_and_verify(self, home: Path) -> None:
        for target in ("install", "verify_install"):
            result = run_make(home, target)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def assert_inventory(self, home: Path, neighbors: set[str]) -> None:
        for relative, expected in RUNTIME_ROOTS.items():
            with self.subTest(runtime=relative):
                root = home / relative
                found = {path.parent.name for path in root.glob("*/SKILL.md")}
                self.assertEqual(found, expected | neighbors)
                self.assertFalse((root / "youtube-channel").is_symlink())
                if expected:
                    policy = "_shared/agent-orchestration-policy.md"
                    self.assertEqual(
                        (root / policy).read_bytes(),
                        (REPO_ROOT / "skills" / policy).read_bytes(),
                    )

    def test_clean_home_gets_only_the_default_packages(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            home = Path(tmpdir)
            (home / ".hermes/skills").mkdir(parents=True)
            (home / ".hermes/profiles/work").mkdir(parents=True)

            self.assert_install_and_verify(home)
            self.assert_inventory(home, set())

            # The first missing package must fail verification even if the
            # rest of the inventory is present.
            (home / ".agents/skills/agent-history/SKILL.md").unlink()
            result = run_make(home, "verify_install")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing", result.stdout)

    def test_upgrade_removes_stale_packages_and_links_on_repeat_runs(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            home = Path(tmpdir)
            youtube_source = home / "youtube-source"
            youtube_source.mkdir()
            (youtube_source / "SKILL.md").write_text("keep source")
            for relative in RUNTIME_ROOTS:
                root = home / relative
                for skill in (*RETIRED_SKILLS, "neighbor"):
                    package = root / skill
                    package.mkdir(parents=True)
                    (package / "SKILL.md").write_text(skill)
                (root / "youtube-channel").symlink_to(youtube_source)
                (root / "pr-review-followthrough").symlink_to(home / "missing")

            for _ in range(2):
                self.assert_install_and_verify(home)
                self.assert_inventory(home, {"neighbor"})
                self.assertEqual((youtube_source / "SKILL.md").read_text(), "keep source")

            stale = home / ".claude/skills/arch-step"
            stale.symlink_to(home / "missing")
            result = run_make(home, "verify_install")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(str(stale), result.stdout)


if __name__ == "__main__":
    unittest.main()
