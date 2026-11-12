"""Unit tests for LRUCache."""

import unittest

from lru_cache import LRUCache


class TestLRUCache(unittest.TestCase):
    def test_evicts_least_recently_used(self) -> None:
        cache: LRUCache[str, int] = LRUCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        self.assertEqual(cache.get("a"), 1)
        evicted = cache.put("c", 3)
        self.assertEqual(evicted, ("b", 2))
        self.assertIsNone(cache.get("b"))
        self.assertEqual(cache.get("c"), 3)

    def test_peek_does_not_promote(self) -> None:
        cache: LRUCache[str, int] = LRUCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        self.assertEqual(cache.peek("a"), 1)
        evicted = cache.put("c", 3)
        self.assertEqual(evicted, ("a", 1))

    def test_delete_and_metrics(self) -> None:
        cache: LRUCache[str, int] = LRUCache(2)
        cache.put("x", 10)
        self.assertEqual(cache.get("x"), 10)
        self.assertIsNone(cache.get("y"))
        self.assertAlmostEqual(cache.hit_rate, 0.5)
        self.assertTrue(cache.delete("x"))
        self.assertFalse(cache.delete("x"))

    def test_invalid_capacity(self) -> None:
        with self.assertRaises(ValueError):
            LRUCache(0)


if __name__ == "__main__":
    unittest.main()
