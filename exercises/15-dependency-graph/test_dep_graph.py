"""Unit tests for dep_graph."""

import unittest

from dep_graph import impacted_packages, transitive_dependencies


class TestDepGraph(unittest.TestCase):
    def test_transitive_and_impact(self) -> None:
        graph = {
            "app": ["api", "ui"],
            "api": ["core"],
            "ui": ["core"],
            "core": [],
        }
        self.assertEqual(transitive_dependencies(graph, "app"), ["api", "core", "ui"])
        self.assertEqual(impacted_packages(graph, "core"), ["api", "app", "ui"])


if __name__ == "__main__":
    unittest.main()
