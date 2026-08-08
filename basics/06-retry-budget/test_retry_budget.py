"""Unit tests for RetryBudget."""

import unittest

from retry_budget import RetryBudget


class TestRetryBudget(unittest.TestCase):
    def test_budget_depletes_and_replenishes(self) -> None:
        budget = RetryBudget(ratio=0.5, min_reserve=1, max_tokens=5)
        self.assertTrue(budget.can_retry())
        self.assertFalse(budget.can_retry())
        budget.record_request()
        budget.record_request()
        self.assertTrue(budget.can_retry())


if __name__ == "__main__":
    unittest.main()
