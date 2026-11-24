"""Unit tests for BloomFilter."""

import unittest

from bloom_filter import BloomFilter


class TestBloomFilter(unittest.TestCase):
    def test_no_false_negatives(self) -> None:
        bf = BloomFilter(expected_items=100, false_positive_rate=0.01)
        words = [f"item-{i}" for i in range(50)]
        for word in words:
            bf.add(word)
        for word in words:
            self.assertIn(word, bf)

    def test_low_false_positives(self) -> None:
        bf = BloomFilter(expected_items=200, false_positive_rate=0.02)
        for i in range(200):
            bf.add(f"present-{i}")
        false_positives = sum(1 for i in range(500) if f"absent-{i}" in bf)
        self.assertLess(false_positives, 30)


if __name__ == "__main__":
    unittest.main()
