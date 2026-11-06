"""Unit tests for parse_dotenv."""

import unittest

from dotenv_parser import parse_dotenv


class TestDotenvParser(unittest.TestCase):
    def test_parses_dotenv_lines(self) -> None:
        raw = """
        # comment
        PORT=8000
        export API_URL="https://example.com"
        SECRET='abc123'
        """
        self.assertEqual(
            parse_dotenv(raw),
            {"PORT": "8000", "API_URL": "https://example.com", "SECRET": "abc123"},
        )


if __name__ == "__main__":
    unittest.main()
