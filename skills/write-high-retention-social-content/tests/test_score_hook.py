import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from score_hook import evaluate_hook  # noqa: E402


class ScoreHookTests(unittest.TestCase):
    def test_perfect_candidate(self):
        result = evaluate_hook(
            {"specificity": 3, "consequence": 3, "open_tension": 3, "proof": 3, "ease": 3},
            {"audience_fit": True, "platform_fit": True, "integrity": True},
        )
        self.assertEqual(result.raw_score, 15)
        self.assertEqual(result.decision, "TEST_CANDIDATE")

    def test_integrity_failure_blocks(self):
        result = evaluate_hook(
            {"specificity": 3, "consequence": 3, "open_tension": 2, "proof": 3, "ease": 3},
            {"audience_fit": True, "platform_fit": True, "integrity": False},
        )
        self.assertEqual(result.decision, "BLOCK")

    def test_ease_zero_discards(self):
        result = evaluate_hook(
            {"specificity": 3, "consequence": 3, "open_tension": 3, "proof": 3, "ease": 0},
            {"audience_fit": True, "platform_fit": True, "integrity": True},
        )
        self.assertEqual(result.decision, "DISCARD")

    def test_factual_claim_without_proof_is_capped(self):
        result = evaluate_hook(
            {"specificity": 3, "consequence": 3, "open_tension": 3, "proof": 0, "ease": 3},
            {"audience_fit": True, "platform_fit": True, "integrity": True},
            factual_claim=True,
        )
        self.assertEqual(result.raw_score, 12)
        self.assertEqual(result.effective_score, 9)
        self.assertIn("Proof = 0", result.caps[0])

    def test_vague_maximum_tension_is_capped(self):
        result = evaluate_hook(
            {"specificity": 1, "consequence": 3, "open_tension": 3, "proof": 3, "ease": 3},
            {"audience_fit": True, "platform_fit": True, "integrity": True},
        )
        self.assertEqual(result.effective_score, 9)
        self.assertTrue(any("clickbait" in cap.lower() for cap in result.caps))

    def test_audience_failure_requires_adaptation(self):
        result = evaluate_hook(
            {"specificity": 3, "consequence": 3, "open_tension": 2, "proof": 3, "ease": 3},
            {"audience_fit": False, "platform_fit": True, "integrity": True},
        )
        self.assertEqual(result.decision, "ADAPT")

    def test_mid_score_revision(self):
        result = evaluate_hook(
            {"specificity": 2, "consequence": 2, "open_tension": 2, "proof": 2, "ease": 2},
            {"audience_fit": True, "platform_fit": True, "integrity": True},
        )
        self.assertEqual(result.decision, "REVISE_THEN_TEST")

    def test_invalid_score_raises(self):
        with self.assertRaises(ValueError):
            evaluate_hook(
                {"specificity": 4, "consequence": 2, "open_tension": 2, "proof": 2, "ease": 2},
                {"audience_fit": True, "platform_fit": True, "integrity": True},
            )

    def test_low_consequence_gets_revision(self):
        result = evaluate_hook(
            {"specificity": 3, "consequence": 1, "open_tension": 2, "proof": 3, "ease": 3},
            {"audience_fit": True, "platform_fit": True, "integrity": True},
        )
        self.assertTrue(any("consequence" in item.lower() for item in result.required_revisions))


if __name__ == "__main__":
    unittest.main()
