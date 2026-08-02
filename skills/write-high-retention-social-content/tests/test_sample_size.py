import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from calculate_ab_sample_size import calculate_sample_size  # noqa: E402


class SampleSizeTests(unittest.TestCase):
    def test_relative_effect(self):
        plan = calculate_sample_size(0.10, 0.10, effect_type="relative")
        self.assertAlmostEqual(plan.variant_rate, 0.11)
        self.assertGreater(plan.sample_per_variant, 0)
        self.assertEqual(plan.total_sample, plan.sample_per_variant * 2)

    def test_absolute_effect(self):
        plan = calculate_sample_size(0.10, 0.02, effect_type="absolute")
        self.assertAlmostEqual(plan.variant_rate, 0.12)
        self.assertAlmostEqual(plan.absolute_effect, 0.02)

    def test_larger_effect_needs_smaller_sample(self):
        small = calculate_sample_size(0.10, 0.05, effect_type="relative")
        large = calculate_sample_size(0.10, 0.20, effect_type="relative")
        self.assertGreater(small.sample_per_variant, large.sample_per_variant)

    def test_invalid_rate(self):
        with self.assertRaises(ValueError):
            calculate_sample_size(1.0, 0.10)

    def test_impossible_variant_rate(self):
        with self.assertRaises(ValueError):
            calculate_sample_size(0.90, 0.20, effect_type="relative")


if __name__ == "__main__":
    unittest.main()
