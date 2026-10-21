"""Unit tests for bounded_memoize."""

import unittest

from memoize import bounded_memoize


class TestMemoize(unittest.TestCase):
    def test_caches_and_evicts_oldest(self) -> None:
        calls = 0

        @bounded_memoize(maxsize=2)
        def add(a: int, b: int = 0) -> int:
            nonlocal calls
            calls += 1
            return a + b

        self.assertEqual(add(1, b=2), 3)
        self.assertEqual(add(1, b=2), 3)
        self.assertEqual(calls, 1)
        add(2, b=2)
        add(3, b=2)  # evicts (1, b=2)
        add(1, b=2)
        self.assertEqual(calls, 4)


if __name__ == "__main__":
    unittest.main()
