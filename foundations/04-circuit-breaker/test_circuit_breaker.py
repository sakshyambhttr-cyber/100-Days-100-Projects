"""Unit tests for CircuitBreaker."""

import unittest

from circuit_breaker import CircuitBreaker, CircuitOpenError, CircuitState


class FakeClock:
    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        return self.t


class TestCircuitBreaker(unittest.TestCase):
    def test_opens_and_recovers(self) -> None:
        clock = FakeClock()
        cb = CircuitBreaker(failure_threshold=2, recovery_timeout=5.0, clock=clock)

        for _ in range(2):
            with self.assertRaises(RuntimeError):
                cb.call(lambda: (_ for _ in ()).throw(RuntimeError("down")))

        self.assertEqual(cb.state, CircuitState.OPEN)
        with self.assertRaises(CircuitOpenError):
            cb.call(lambda: "blocked")

        clock.t = 5.0
        self.assertEqual(cb.state, CircuitState.HALF_OPEN)
        self.assertEqual(cb.call(lambda: "recovered"), "recovered")
        self.assertEqual(cb.state, CircuitState.CLOSED)


if __name__ == "__main__":
    unittest.main()
