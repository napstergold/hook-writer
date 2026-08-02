import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_copy import lint_multimodal, lint_text  # noqa: E402


def codes(items):
    return {item.code for item in items}


class ValidateCopyTests(unittest.TestCase):
    def test_empty_draft(self):
        self.assertIn("EMPTY_DRAFT", codes(lint_text("  \n")))

    def test_empty_suspense(self):
        warnings = lint_text("Something big is happening in AI, and you won't believe what comes next.")
        self.assertIn("EMPTY_SUSPENSE", codes(warnings))
        self.assertIn("GENERIC_META_OPEN", codes(warnings))

    def test_strong_draft_has_no_deterministic_warning(self):
        text = (
            "Our highest-retention video produced the fewest trial users.\n\n"
            "The opening promised a broad AI story while the product solved a narrow operating problem.\n\n"
            "The hook selected the wrong curiosity."
        )
        self.assertEqual(lint_text(text), [])

    def test_guarantee_and_passive_income(self):
        warnings = lint_text("This is guaranteed passive income with no downside.")
        self.assertIn("GUARANTEE", codes(warnings))
        self.assertIn("PASSIVE_INCOME", codes(warnings))

    def test_numeric_claim_requires_verification(self):
        warnings = lint_text("Our conversion rose 42% in one week.")
        self.assertIn("CLAIM_VERIFY", codes(warnings))

    def test_hook_echo(self):
        warnings = lint_text(
            "Our best campaign produced the worst customers.\n"
            "The best campaign produced our worst customers."
        )
        self.assertIn("HOOK_ECHO", codes(warnings))

    def test_generic_cta(self):
        warnings = lint_text("The metric selected the wrong audience.\n\nThoughts?")
        self.assertIn("GENERIC_CTA", codes(warnings))

    def test_stacked_questions(self):
        warnings = lint_text("Why did it fail? Who caused it? What happened next?")
        self.assertIn("STACKED_QUESTIONS", codes(warnings))

    def test_modality_duplication(self):
        warnings = lint_multimodal({
            "spoken": "Our cheapest leads became our most expensive customers.",
            "overlay": "Our cheapest leads became our most expensive customers",
            "visual": "Dashboard with CPL falling and CAC rising",
        })
        self.assertIn("MODALITY_DUPLICATION", codes(warnings))

    def test_complementary_modalities(self):
        warnings = lint_multimodal({
            "spoken": "Our cost per lead fell while customer acquisition cost rose.",
            "overlay": "CHEAPER LEADS ≠ CHEAPER CUSTOMERS",
            "visual": "A real dashboard with CPL down and CAC up",
        })
        self.assertNotIn("MODALITY_DUPLICATION", codes(warnings))

    def test_weak_visual_hook(self):
        warnings = lint_multimodal({
            "spoken": "Our highest-retention video produced the fewest buyers.",
            "visual": "Creator pointing at text over generic B-roll",
        })
        self.assertIn("WEAK_VISUAL_HOOK", codes(warnings))

    def test_fake_scarcity(self):
        warnings = lint_text("Only 7 spots remain for this program.")
        self.assertIn("SCARCITY_VERIFY", codes(warnings))


if __name__ == "__main__":
    unittest.main()
