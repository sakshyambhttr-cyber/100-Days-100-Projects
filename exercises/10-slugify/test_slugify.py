"""Unit tests for slugify."""

import unittest

from slugify import slugify


class TestSlugify(unittest.TestCase):
    def test_unicode_and_length_cap(self) -> None:
        self.assertEqual(slugify("Café & Crème Brûlée!"), "cafe-creme-brulee")
        self.assertEqual(slugify("alpha beta gamma", max_length=11), "alpha-beta")


if __name__ == "__main__":
    unittest.main()
