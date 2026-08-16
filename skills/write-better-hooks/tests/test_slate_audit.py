import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from audit_hook_slate import audit_slate  # noqa: E402


def codes(items):
    return {item.code for item in items}


def candidate(hook, angle, driver, disclosure, proof, modality):
    return {
        "hook": hook,
        "angle": angle,
        "driver": driver,
        "disclosure_mode": disclosure,
        "proof_mode": proof,
        "modality": modality,
    }


class SlateAuditTests(unittest.TestCase):
    def diverse_slate(self):
        return [
            candidate("High retention can make a campaign worse.", "trade-off", "utility", "answer-first", "data", "written"),
            candidate("Our highest-retention video produced the fewest trial users.", "surprising result", "surprise", "evidence-first", "dashboard", "spoken+visual"),
            candidate("Watch time rose. Buyer intent fell.", "contradiction", "curiosity", "contradiction-first", "comparison", "overlay+visual"),
            candidate("The campaign with the cheapest leads had the highest refund rate.", "hidden cost", "loss", "problem-first", "cohort data", "written"),
            candidate("These two videos reached the same audience. One produced half the buyers.", "comparison", "utility", "demonstration-first", "side-by-side demo", "visual+spoken"),
            candidate("At 2:13 a.m., the flat result ended the next experiment cycle.", "decision", "curiosity", "scene-first", "artifact", "spoken+visual"),
            candidate("I optimized the hook for clicks and selected people who would never buy.", "mistake", "trust", "confession-first", "first-hand+data", "written"),
            candidate("Why did cheaper traffic create more expensive customers?", "mechanism", "curiosity", "question-first", "funnel data", "title"),
        ]

    def test_diverse_slate_passes(self):
        warnings = audit_slate(self.diverse_slate())
        self.assertEqual(warnings, [])

    def test_exact_duplicate(self):
        slate = self.diverse_slate()
        slate[-1] = dict(slate[0])
        self.assertIn("EXACT_DUPLICATE", codes(audit_slate(slate)))

    def test_duplicate_genome(self):
        slate = self.diverse_slate()
        slate[1].update({
            "angle": slate[0]["angle"],
            "driver": slate[0]["driver"],
            "disclosure_mode": slate[0]["disclosure_mode"],
            "proof_mode": slate[0]["proof_mode"],
            "modality": slate[0]["modality"],
        })
        self.assertIn("DUPLICATE_GENOME", codes(audit_slate(slate)))

    def test_low_diversity(self):
        slate = [
            candidate(f"Our campaign result number {i} was surprising.", "result", "surprise", "evidence-first", "data", "written")
            for i in range(8)
        ]
        warning_codes = codes(audit_slate(slate))
        self.assertIn("LOW_DISCLOSURE_DIVERSITY", warning_codes)
        self.assertIn("LOW_ANGLE_DIVERSITY", warning_codes)
        self.assertIn("LOW_PROOF_DIVERSITY", warning_codes)
        self.assertIn("LOW_MODALITY_DIVERSITY", warning_codes)

    def test_missing_fields(self):
        slate = self.diverse_slate()
        del slate[0]["proof_mode"]
        self.assertIn("MISSING_FIELDS", codes(audit_slate(slate)))

    def test_too_few_candidates(self):
        warnings = audit_slate(self.diverse_slate()[:3])
        self.assertIn("TOO_FEW_CANDIDATES", codes(warnings))


if __name__ == "__main__":
    unittest.main()
