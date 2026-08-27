"""Unit tests for InvertedIndex."""

import unittest

from inverted_index import InvertedIndex


class TestInvertedIndex(unittest.TestCase):
    def test_and_query(self) -> None:
        idx = InvertedIndex()
        idx.add("d1", "Python async HTTP client")
        idx.add("d2", "Python CLI parser")
        idx.add("d3", "Go HTTP server")
        self.assertEqual(idx.search("python http"), ["d1"])
        self.assertEqual(idx.search("python"), ["d1", "d2"])


if __name__ == "__main__":
    unittest.main()
