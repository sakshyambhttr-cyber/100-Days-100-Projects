"""Unit tests for resolve_execution_order."""

import unittest

from dag import CycleError, resolve_execution_order


class TestDagScheduler(unittest.TestCase):
    def test_valid_order(self) -> None:
        order = resolve_execution_order(
            {
                "deploy": ["build", "test"],
                "test": ["build"],
                "build": [],
            }
        )
        self.assertEqual(order, ["build", "test", "deploy"])

    def test_detects_cycle(self) -> None:
        with self.assertRaises(CycleError):
            resolve_execution_order({"a": ["b"], "b": ["a"]})


if __name__ == "__main__":
    unittest.main()
