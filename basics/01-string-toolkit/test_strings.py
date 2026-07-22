"""Unit tests for strings."""

import unittest

from strings import to_camel_case, to_snake_case, wrap_lines


class TestStrings(unittest.TestCase):
    def test_case_conversions_and_wrap(self) -> None:
        self.assertEqual(to_snake_case("HTTPServerConfig"), "http_server_config")
        self.assertEqual(to_camel_case("user_profile_id"), "userProfileId")
        self.assertEqual(wrap_lines("alpha beta gamma delta", width=10), ["alpha beta", "gamma", "delta"])


if __name__ == "__main__":
    unittest.main()
