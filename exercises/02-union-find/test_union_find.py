"""Unit tests for DisjointSet."""

import unittest

from union_find import DisjointSet


class TestDisjointSet(unittest.TestCase):
    def test_components_and_connectivity(self) -> None:
        dsu = DisjointSet(5)
        self.assertEqual(dsu.components, 5)
        self.assertTrue(dsu.union(0, 1))
        self.assertTrue(dsu.union(1, 2))
        self.assertFalse(dsu.union(0, 2))
        self.assertTrue(dsu.connected(0, 2))
        self.assertFalse(dsu.connected(0, 3))
        self.assertEqual(dsu.components, 3)


if __name__ == "__main__":
    unittest.main()
