import json
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = "thermo-nuclear-code-quality-review"
VENDOR_ROOT = REPO_ROOT / "vendor/cursor/plugins/cursor-team-kit"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class VendoredSkillInstallInventoryTests(unittest.TestCase):
    def test_vendored_cursor_team_kit_package_is_present_with_provenance(self) -> None:
        skill_path = VENDOR_ROOT / f"skills/{SKILL_NAME}/SKILL.md"
        manifest_path = VENDOR_ROOT / ".cursor-plugin/plugin.json"
        license_path = VENDOR_ROOT / "LICENSE"

        self.assertTrue(skill_path.is_file())
        self.assertTrue(manifest_path.is_file())
        self.assertTrue(license_path.is_file())

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "cursor-team-kit")
        self.assertEqual(manifest["license"], "MIT")
        self.assertEqual(manifest["skills"], "./skills/")
        self.assertIn(SKILL_NAME, read(VENDOR_ROOT / "README.md"))
        self.assertIn(f"name: {SKILL_NAME}", read(skill_path))


if __name__ == "__main__":
    unittest.main()
