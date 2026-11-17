"""Unit tests for retry_call and compute_delay."""

import unittest

from retry import compute_delay, retry_call


class TestRetryBackoff(unittest.TestCase):
    def test_retries_until_success(self) -> None:
        calls = 0
        delays: list[float] = []

        def flaky() -> str:
            nonlocal calls
            calls += 1
            if calls < 3:
                raise RuntimeError("transient")
            return "ok"

        result = retry_call(
            flaky,
            max_attempts=4,
            retry_on=(RuntimeError,),
            base_delay=1.0,
            jitter=False,
            sleeper=delays.append,
        )
        self.assertEqual(result, "ok")
        self.assertEqual(delays, [1.0, 2.0])

    def test_exhausts_and_raises(self) -> None:
        with self.assertRaises(ValueError):
            retry_call(lambda: (_ for _ in ()).throw(ValueError("bad")), max_attempts=2, sleeper=lambda _: None)

    def test_compute_delay_caps(self) -> None:
        self.assertEqual(compute_delay(5, base_delay=1.0, max_delay=10.0, jitter=False), 10.0)


if __name__ == "__main__":
    unittest.main()
