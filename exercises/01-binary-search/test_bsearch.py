"""Unit tests for bsearch."""

import unittest

from bsearch import lower_bound, search_rotated, upper_bound


class TestBinarySearch(unittest.TestCase):
    def test_bounds_with_duplicates(self) -> None:
        arr = [1, 2, 2, 2, 5, 8]
        self.assertEqual(lower_bound(arr, 2), 1)
        self.assertEqual(upper_bound(arr, 2), 4)
        self.assertEqual(lower_bound(arr, 9), 6)

    def test_rotated_search(self) -> None:
        arr = [4, 5, 6, 7, 0, 1, 2]
        self.assertEqual(search_rotated(arr, 0), 4)
        self.assertEqual(search_rotated(arr, 3), -1)


if __name__ == "__main__":
    unittest.main()
