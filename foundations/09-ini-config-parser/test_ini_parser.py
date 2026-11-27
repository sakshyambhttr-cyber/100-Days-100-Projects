"""Unit tests for ConfigDocument."""

import unittest

from ini_parser import ConfigDocument


class TestConfigDocument(unittest.TestCase):
    def test_parses_sections_and_types(self) -> None:
        doc = ConfigDocument.parse(
            """
            # Global settings
            [server]
            port = 8080
            tls = true
            """
        )
        self.assertEqual(doc.get_int("server", "port"), 8080)
        self.assertTrue(doc.get_bool("server", "tls"))
        self.assertEqual(doc.get("server", "host", "127.0.0.1"), "127.0.0.1")

    def test_rejects_malformed_line(self) -> None:
        with self.assertRaises(ValueError):
            ConfigDocument.parse("invalid_line_without_equals")


if __name__ == "__main__":
    unittest.main()
