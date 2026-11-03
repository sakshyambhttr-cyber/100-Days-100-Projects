"""Unit tests for parse_logfmt."""

import unittest

from logfmt import parse_logfmt


class TestLogfmt(unittest.TestCase):
    def test_parses_mixed_fields(self) -> None:
        line = 'ts=2026-10-05T10:00:00Z level=info msg="user signed in" status=200'
        self.assertEqual(
            parse_logfmt(line),
            {
                "ts": "2026-10-05T10:00:00Z",
                "level": "info",
                "msg": "user signed in",
                "status": "200",
            },
        )


if __name__ == "__main__":
    unittest.main()
