import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class EvalDatasetTests(unittest.TestCase):
    def test_cases_are_valid_and_unique(self):
        path = ROOT / "evals" / "cases.jsonl"
        cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertGreaterEqual(len(cases), 10)
        ids = [case["id"] for case in cases]
        self.assertEqual(len(ids), len(set(ids)))
        for case in cases:
            self.assertTrue(case.get("prompt"))
            self.assertTrue(case.get("must"))
            self.assertTrue(case.get("must_not"))

    def test_rubric_has_hard_failures(self):
        text = (ROOT / "evals" / "rubric.md").read_text(encoding="utf-8")
        self.assertIn("Hard failures", text)
        self.assertIn("Integrity", text)
        self.assertIn("Qualified fit", text)


if __name__ == "__main__":
    unittest.main()
