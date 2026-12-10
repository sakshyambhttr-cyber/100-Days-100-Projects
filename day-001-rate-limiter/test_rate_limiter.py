"""Unit tests for TokenBucket rate limiter."""

import unittest

from rate_limiter import TokenBucket


class FakeClock:
    def __init__(self, start: float = 0.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class TestTokenBucket(unittest.TestCase):
    def test_consumes_and_refills(self) -> None:
        clock = FakeClock()
        bucket = TokenBucket(capacity=2, refill_rate=1.0, clock=clock)

        self.assertTrue(bucket.allow())
        self.assertTrue(bucket.allow())
        self.assertFalse(bucket.allow())

        clock.advance(1.5)
        self.assertTrue(bucket.allow())
        self.assertFalse(bucket.allow())

    def test_caps_at_capacity(self) -> None:
        clock = FakeClock()
        bucket = TokenBucket(capacity=3, refill_rate=2.0, clock=clock)
        bucket.allow(2.0)
        clock.advance(100.0)
        self.assertAlmostEqual(bucket.available_tokens, 3.0)

    def test_rejects_non_positive_config(self) -> None:
        with self.assertRaises(ValueError):
            TokenBucket(capacity=0, refill_rate=1.0)
        with self.assertRaises(ValueError):
            TokenBucket(capacity=1, refill_rate=-1.0)


if __name__ == "__main__":
    unittest.main()
