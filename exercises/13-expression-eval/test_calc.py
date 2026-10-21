"""Unit tests for evaluate_expression."""

import unittest

from calc import evaluate_expression


class TestCalc(unittest.TestCase):
    def test_precedence_and_parens(self) -> None:
        self.assertAlmostEqual(evaluate_expression("2 + 3 * (4 - 1)"), 11.0)
        self.assertAlmostEqual(evaluate_expression("(10 + 5) / 3"), 5.0)

    def test_rejects_bad_syntax(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_expression("(1 + 2")


if __name__ == "__main__":
    unittest.main()
