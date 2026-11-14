"""Unit tests for AutocompleteTrie."""

import unittest

from trie import AutocompleteTrie


class TestAutocompleteTrie(unittest.TestCase):
    def test_insert_and_ranked_suggestions(self) -> None:
        trie = AutocompleteTrie()
        trie.insert("python", weight=5)
        trie.insert("pytest", weight=8)
        trie.insert("pypy", weight=2)
        trie.insert("rust", weight=10)

        self.assertTrue(trie.contains("python"))
        self.assertFalse(trie.contains("py"))
        self.assertEqual(trie.suggest("py", limit=2), ["pytest", "python"])

    def test_unknown_prefix_and_empty_word(self) -> None:
        trie = AutocompleteTrie()
        self.assertEqual(trie.suggest("none"), [])
        with self.assertRaises(ValueError):
            trie.insert("")


if __name__ == "__main__":
    unittest.main()
