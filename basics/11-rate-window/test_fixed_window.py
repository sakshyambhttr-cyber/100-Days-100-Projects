"""Unit tests for FixedWindowCounter."""

import unittest

from fixed_window import FixedWindowCounter


class FakeClock:
    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        return self.t


class TestFixedWindow(unittest.TestCase):
    def test_resets_on_next_bucket(self) -> None:
        clock = FakeClock()
        counter = FixedWindowCounter(limit=2, window_seconds=10.0, clock=clock)
        self.assertTrue(counter.allow("k"))
        self.assertTrue(counter.allow("k"))
        self.assertFalse(counter.allow("k"))
        clock.t = 10.0
        self.assertTrue(counter.allow("k"))


if __name__ == "__main__":
    unittest.main()
