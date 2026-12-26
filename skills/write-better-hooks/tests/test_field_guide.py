import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "references" / "field-guide"
LINK_RE = re.compile(r"\]\(([^)#]+)\)")
LOCAL_REF_RE = re.compile(r"`((?:references|assets)/[^`\s]+)`")


class FieldGuideTests(unittest.TestCase):
    def test_index_links_resolve_and_cover_every_folder(self):
        text = (GUIDE / "index.md").read_text(encoding="utf-8")
        links = [link for link in LINK_RE.findall(text) if not link.startswith("http")]
        for link in links:
            self.assertTrue((GUIDE / link).exists(), link)
        folders = {item.name for item in GUIDE.iterdir() if item.is_dir()}
        self.assertEqual(folders, {link.split("/")[0] for link in links if "/" in link})

    def test_entry_file_references_resolve(self):
        for guide in GUIDE.glob("*/guide.md"):
            for ref in LOCAL_REF_RE.findall(guide.read_text(encoding="utf-8")):
                self.assertTrue((guide.parent / ref).exists(), f"{guide.parent.name}/{ref}")

    def test_attribution_is_present(self):
        self.assertIn("Copyright (c) 2026 Vyral", (GUIDE / "LICENSE.txt").read_text(encoding="utf-8"))
        self.assertIn("unverified", (GUIDE / "index.md").read_text(encoding="utf-8"))

    def test_playbooks_have_no_promotion_or_nested_skills(self):
        self.assertEqual(list(GUIDE.rglob("SKILL.md")), [])
        for path in GUIDE.glob("*/**/*.md"):
            text = path.read_text(encoding="utf-8").lower()
            for term in ("vyral", "paid product"):
                self.assertNotIn(term, text, str(path.relative_to(GUIDE)))


if __name__ == "__main__":
    unittest.main()
