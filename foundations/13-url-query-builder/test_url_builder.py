"""Unit tests for build_url."""

import unittest

from url_builder import build_url


class TestUrlBuilder(unittest.TestCase):
    def test_merges_sorts_and_removes_none(self) -> None:
        url = build_url(
            "https://api.example.com/items?z=1&old=remove",
            {"a": True, "page": 2, "old": None},
        )
        self.assertEqual(url, "https://api.example.com/items?a=true&page=2&z=1")


if __name__ == "__main__":
    unittest.main()
