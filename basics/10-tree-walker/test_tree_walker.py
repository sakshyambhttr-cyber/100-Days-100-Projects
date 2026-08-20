"""Unit tests for tree_walker."""

import unittest

from tree_walker import TreeNode, level_order, preorder


class TestTreeWalker(unittest.TestCase):
    def test_traversals(self) -> None:
        root = TreeNode("root", [TreeNode("a", [TreeNode("a1")]), TreeNode("b")])
        self.assertEqual(preorder(root), ["root", "a", "a1", "b"])
        self.assertEqual(level_order(root), [["root"], ["a", "b"], ["a1"]])


if __name__ == "__main__":
    unittest.main()
