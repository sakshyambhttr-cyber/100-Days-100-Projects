"""Unit tests for shortest_path."""

import unittest

from dijkstra import shortest_path


class TestDijkstra(unittest.TestCase):
    def test_finds_optimal_route(self) -> None:
        graph = {
            "A": [("B", 4), ("C", 1)],
            "C": [("B", 2), ("D", 5)],
            "B": [("D", 1)],
            "D": [],
        }
        self.assertEqual(shortest_path(graph, "A", "D"), (4.0, ["A", "C", "B", "D"]))
        self.assertIsNone(shortest_path(graph, "D", "A"))


if __name__ == "__main__":
    unittest.main()
