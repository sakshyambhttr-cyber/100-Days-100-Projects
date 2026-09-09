"""Unit tests for deep_merge."""

import unittest

from deep_merge import deep_merge


class TestDeepMerge(unittest.TestCase):
    def test_recursive_merge_without_mutating_inputs(self) -> None:
        base = {"db": {"host": "localhost", "port": 5432}, "debug": False}
        override = {"db": {"port": 5433}, "workers": 4}
        merged = deep_merge(base, override)
        self.assertEqual(merged, {"db": {"host": "localhost", "port": 5433}, "debug": False, "workers": 4})
        self.assertEqual(base["db"]["port"], 5432)


if __name__ == "__main__":
    unittest.main()
