"""Unit tests for SemVer."""

import unittest

from semver import SemVer


class TestSemVer(unittest.TestCase):
    def test_precedence_and_build_metadata(self) -> None:
        alpha = SemVer.parse("1.0.0-alpha.1")
        beta = SemVer.parse("1.0.0-alpha.beta")
        final = SemVer.parse("1.0.0+build.42")
        final_plain = SemVer.parse("1.0.0")
        self.assertLess(alpha, beta)
        self.assertLess(beta, final)
        self.assertEqual(final, final_plain)

    def test_invalid_leading_zero(self) -> None:
        with self.assertRaises(ValueError):
            SemVer.parse("01.0.0")


if __name__ == "__main__":
    unittest.main()
