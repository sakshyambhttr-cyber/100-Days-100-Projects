"""Unit tests for csv_agg."""

import unittest

from csv_agg import aggregate_sum_by


class TestCsvAgg(unittest.TestCase):
    def test_sums_by_group(self) -> None:
        data = "team,points\nalpha,10\nbeta,5\nalpha,7.5\n"
        self.assertEqual(aggregate_sum_by(data, "team", "points"), {"alpha": 17.5, "beta": 5.0})


if __name__ == "__main__":
    unittest.main()
