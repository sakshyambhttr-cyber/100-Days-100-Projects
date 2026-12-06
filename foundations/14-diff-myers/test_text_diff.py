"""Unit tests for unified_diff_summary."""

import unittest

from text_diff import unified_diff_summary


class TestTextDiff(unittest.TestCase):
    def test_counts_added_and_removed_lines(self) -> None:
        diff, stats = unified_diff_summary("a\nb\nc", "a\nx\ny\nc")
        self.assertEqual(stats, {"added": 2, "removed": 1})
        self.assertIn("-b", diff)
        self.assertIn("+x", diff)


if __name__ == "__main__":
    unittest.main()
