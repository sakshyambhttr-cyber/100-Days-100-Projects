"""Unit tests for paginate."""

import unittest

from paginator import paginate


class TestPaginator(unittest.TestCase):
    def test_slices_and_flags(self) -> None:
        p = paginate(list(range(25)), page=2, per_page=10)
        self.assertEqual(p.items, list(range(10, 20)))
        self.assertEqual(p.total_pages, 3)
        self.assertTrue(p.has_prev)
        self.assertTrue(p.has_next)


if __name__ == "__main__":
    unittest.main()
