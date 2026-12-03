"""Unit tests for SlidingWindowLimiter."""

import unittest

from sliding_window import SlidingWindowLimiter


class FakeClock:
    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        return self.t


class TestSlidingWindowLimiter(unittest.TestCase):
    def test_limits_per_key_and_slides(self) -> None:
        clock = FakeClock()
        limiter = SlidingWindowLimiter(max_requests=2, window_seconds=10.0, clock=clock)

        self.assertTrue(limiter.allow("ip1"))
        clock.t = 4.0
        self.assertTrue(limiter.allow("ip1"))
        self.assertFalse(limiter.allow("ip1"))
        self.assertTrue(limiter.allow("ip2"))

        clock.t = 11.0
        self.assertTrue(limiter.allow("ip1"))


if __name__ == "__main__":
    unittest.main()
