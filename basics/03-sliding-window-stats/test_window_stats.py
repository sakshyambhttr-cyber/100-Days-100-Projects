"""Unit tests for window_stats."""

import unittest

from window_stats import MovingAverage, sliding_window_max


class TestWindowStats(unittest.TestCase):
    def test_moving_avg_and_max(self) -> None:
        ma = MovingAverage(3)
        self.assertAlmostEqual(ma.next(1), 1.0)
        self.assertAlmostEqual(ma.next(10), 5.5)
        self.assertAlmostEqual(ma.next(3), 14 / 3)
        self.assertAlmostEqual(ma.next(5), 6.0)
        self.assertEqual(sliding_window_max([1, 3, -1, -3, 5, 3, 6, 7], 3), [3, 3, 5, 5, 6, 7])


if __name__ == "__main__":
    unittest.main()
