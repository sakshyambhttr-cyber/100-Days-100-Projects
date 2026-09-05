"""Unit tests for schedule_slots."""

import unittest

from schedule_slots import free_slots, has_conflict


class TestScheduleSlots(unittest.TestCase):
    def test_conflicts_and_gaps(self) -> None:
        self.assertFalse(has_conflict([(9, 10), (10, 12)]))
        self.assertTrue(has_conflict([(9, 11), (10, 12)]))
        self.assertEqual(free_slots([(10, 12), (14, 15)], 9, 17), [(9, 10), (12, 14), (15, 17)])


if __name__ == "__main__":
    unittest.main()
