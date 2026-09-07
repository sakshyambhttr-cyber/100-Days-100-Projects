"""Unit tests for parse_cli."""

import unittest

from cli_parse import parse_cli


class TestCliParse(unittest.TestCase):
    def test_parses_flags_options_and_double_dash(self) -> None:
        opts, pos = parse_cli(["--verbose", "--port=9000", "--host", "localhost", "run", "--", "--raw"])
        self.assertEqual(opts, {"verbose": True, "port": "9000", "host": "localhost"})
        self.assertEqual(pos, ["run", "--raw"])


if __name__ == "__main__":
    unittest.main()
