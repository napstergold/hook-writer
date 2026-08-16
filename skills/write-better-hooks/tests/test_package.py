import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_package import validate_plugin, validate_skill  # noqa: E402


def codes(items):
    return {item.code for item in items}


class PackageTests(unittest.TestCase):
    def test_current_skill_has_no_high_issues(self):
        issues = validate_skill(ROOT)
        self.assertFalse([issue for issue in issues if issue.severity == "high"], issues)

    def test_broken_reference_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "skill"
            shutil.copytree(ROOT, copy)
            with (copy / "SKILL.md").open("a", encoding="utf-8") as fh:
                fh.write("\nMissing: `references/does-not-exist.md`\n")
            self.assertIn("BROKEN_REFERENCE", codes(validate_skill(copy)))

    def test_readme_is_low_severity_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "skill"
            shutil.copytree(ROOT, copy)
            (copy / "README.md").write_text("extra", encoding="utf-8")
            issues = validate_skill(copy)
            self.assertIn("AUXILIARY_DOC_IN_SKILL", codes(issues))
            self.assertFalse([issue for issue in issues if issue.code == "AUXILIARY_DOC_IN_SKILL" and issue.severity == "high"])

    def test_minimal_plugin_wrapper(self):
        with tempfile.TemporaryDirectory() as tmp:
            plugin = Path(tmp) / "plugin"
            skill_dest = plugin / "skills" / ROOT.name
            skill_dest.parent.mkdir(parents=True)
            shutil.copytree(ROOT, skill_dest)
            manifest_dir = plugin / ".codex-plugin"
            manifest_dir.mkdir()
            (manifest_dir / "plugin.json").write_text(json.dumps({
                "name": "high-retention-content-studio",
                "version": "3.0.0",
                "description": "Evidence-led social content workflow",
                "skills": "./skills/",
            }), encoding="utf-8")
            issues = validate_plugin(plugin)
            self.assertFalse([issue for issue in issues if issue.severity == "high"], issues)

    def test_missing_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIn("MISSING_PLUGIN_MANIFEST", codes(validate_plugin(Path(tmp))))


if __name__ == "__main__":
    unittest.main()
