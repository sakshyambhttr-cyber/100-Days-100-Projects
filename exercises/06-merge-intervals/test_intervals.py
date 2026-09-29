"""Unit tests for intervals."""

import unittest

from intervals import intersect_intervals, merge_intervals


class TestIntervals(unittest.TestCase):
    def test_merge_and_intersect(self) -> None:
        self.assertEqual(merge_intervals([(5, 8), (1, 3), (2, 6)]), [(1, 8)])
        self.assertEqual(
            intersect_intervals([(0, 4), (6, 10)], [(2, 7), (9, 12)]),
            [(2, 4), (6, 7), (9, 10)],
        )


if __name__ == "__main__":
    unittest.main()
