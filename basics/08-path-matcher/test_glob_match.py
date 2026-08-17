"""Unit tests for glob_match."""

import unittest

from glob_match import match_path


class TestGlobMatch(unittest.TestCase):
    def test_double_star_and_wildcards(self) -> None:
        self.assertTrue(match_path("src/**/*.py", "src/api/v1/routes.py"))
        self.assertTrue(match_path("src/**/*.py", "src/main.py"))
        self.assertFalse(match_path("src/*.py", "src/api/routes.py"))
        self.assertTrue(match_path("logs/app-?.txt", "logs/app-1.txt"))


if __name__ == "__main__":
    unittest.main()
