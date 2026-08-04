"""Unit tests for graph_utils."""

import unittest

from graph_utils import bfs_shortest_path, has_directed_cycle


class TestGraphUtils(unittest.TestCase):
    def test_bfs_and_cycle(self) -> None:
        g = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
        self.assertEqual(bfs_shortest_path(g, "A", "D"), ["A", "B", "D"])
        self.assertFalse(has_directed_cycle(g))
        self.assertTrue(has_directed_cycle({"A": ["B"], "B": ["A"]}))


if __name__ == "__main__":
    unittest.main()
