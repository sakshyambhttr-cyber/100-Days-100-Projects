"""Unit tests for TTLStore."""

import unittest

from ttl_store import TTLStore


class FakeClock:
    def __init__(self) -> None:
        self.t = 100.0

    def __call__(self) -> float:
        return self.t


class TestTTLStore(unittest.TestCase):
    def test_expiration_and_purge(self) -> None:
        clock = FakeClock()
        store: TTLStore[str] = TTLStore(clock=clock)
        store.set("session", "abc", ttl_seconds=10.0)
        store.set("forever", "xyz")

        self.assertEqual(store.get("session"), "abc")
        clock.t += 10.0
        self.assertEqual(store.purge_expired(), 1)
        self.assertIsNone(store.get("session"))
        self.assertEqual(store.get("forever"), "xyz")


if __name__ == "__main__":
    unittest.main()
