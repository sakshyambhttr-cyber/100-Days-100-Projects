"""Unit tests for stats_summary."""

import unittest

from stats_summary import percentile, summarize


class TestStatsSummary(unittest.TestCase):
    def test_percentiles_and_summary(self) -> None:
        data = [10.0, 20.0, 30.0, 40.0, 100.0]
        self.assertEqual(percentile(data, 50), 30.0)
        summary = summarize(data)
        self.assertEqual(summary["min"], 10.0)
        self.assertEqual(summary["max"], 100.0)
        self.assertAlmostEqual(summary["mean"], 40.0)


if __name__ == "__main__":
    unittest.main()
