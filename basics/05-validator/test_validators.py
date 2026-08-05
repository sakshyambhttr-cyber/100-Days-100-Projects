"""Unit tests for validators."""

import unittest

from validators import validate_email, validate_port, validate_range


class TestValidators(unittest.TestCase):
    def test_valid_and_invalid_inputs(self) -> None:
        self.assertEqual(validate_port(8080), 8080)
        self.assertEqual(validate_email("User@Example.com "), "user@example.com")
        self.assertEqual(validate_range(5.0, 1.0, 10.0), 5.0)
        with self.assertRaises(ValueError):
            validate_port(70000)
        with self.assertRaises(ValueError):
            validate_email("bad-email")


if __name__ == "__main__":
    unittest.main()
