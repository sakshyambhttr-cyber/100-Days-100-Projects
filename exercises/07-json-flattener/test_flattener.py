"""Unit tests for flattener."""

import unittest

from flattener import flatten_dict, unflatten_dict


class TestFlattener(unittest.TestCase):
    def test_round_trip(self) -> None:
        nested = {"app": {"db": {"host": "localhost", "port": 5432}, "debug": False}}
        flat = flatten_dict(nested)
        self.assertEqual(
            flat,
            {"app.db.host": "localhost", "app.db.port": 5432, "app.debug": False},
        )
        self.assertEqual(unflatten_dict(flat), nested)


if __name__ == "__main__":
    unittest.main()
