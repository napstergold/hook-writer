import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from analyze_performance import aggregate  # noqa: E402


class PerformanceTests(unittest.TestCase):
    def test_aggregate_metrics(self):
        rows = [{
            "platform": "TikTok",
            "disclosure_mode": "evidence-first",
            "impressions": "1000",
            "stops_or_stayed": "400",
            "clicks": "100",
            "qualified_actions": "20",
            "purchases": "10",
            "refunds": "1",
            "revenue": "500",
            "negative_feedback": "2",
            "engaged_views": "300",
            "avg_view_duration_seconds": "8",
        }]
        result = aggregate(rows, ["platform", "disclosure_mode"])[0]
        self.assertEqual(result["select_or_stop_rate"], 0.4)
        self.assertEqual(result["ctr"], 0.1)
        self.assertEqual(result["qualified_actions_per_1000_impressions"], 20.0)
        self.assertEqual(result["qualified_actions_per_click"], 0.2)
        self.assertEqual(result["refund_rate"], 0.1)
        self.assertEqual(result["revenue_per_1000_impressions"], 500.0)

    def test_grouping(self):
        rows = [
            {"platform": "X", "disclosure_mode": "answer-first", "impressions": "100", "qualified_actions": "1"},
            {"platform": "X", "disclosure_mode": "answer-first", "impressions": "200", "qualified_actions": "4"},
            {"platform": "X", "disclosure_mode": "question-first", "impressions": "100", "qualified_actions": "0"},
        ]
        result = aggregate(rows, ["platform", "disclosure_mode"])
        self.assertEqual(len(result), 2)
        answer = next(item for item in result if item["disclosure_mode"] == "answer-first")
        self.assertEqual(answer["impressions"], 300)
        self.assertAlmostEqual(answer["qualified_actions_per_1000_impressions"], 16.6667)

    def test_weighted_average_duration(self):
        rows = [
            {"platform": "Reels", "disclosure_mode": "demo", "engaged_views": "100", "avg_view_duration_seconds": "10"},
            {"platform": "Reels", "disclosure_mode": "demo", "engaged_views": "300", "avg_view_duration_seconds": "20"},
        ]
        result = aggregate(rows, ["platform"])[0]
        self.assertEqual(result["weighted_avg_view_duration_seconds"], 17.5)

    def test_zero_denominators_return_none(self):
        result = aggregate([{"platform": "LinkedIn", "impressions": "0"}], ["platform"])[0]
        self.assertIsNone(result["ctr"])
        self.assertIsNone(result["qualified_actions_per_1000_impressions"])

    def test_invalid_numeric_value(self):
        with self.assertRaises(ValueError):
            aggregate([{"platform": "X", "impressions": "many"}], ["platform"])


if __name__ == "__main__":
    unittest.main()
