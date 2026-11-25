"""Unit tests for CronSchedule."""

import datetime as dt
import unittest

from cron_matcher import CronSchedule


class TestCronSchedule(unittest.TestCase):
    def test_weekday_noon_match(self) -> None:
        sched = CronSchedule("0 12 * * 1-5")
        thu = dt.datetime(2026, 12, 10, 12, 0)
        sat = dt.datetime(2026, 12, 12, 12, 0)
        self.assertTrue(sched.matches(thu))
        self.assertFalse(sched.matches(sat))

    def test_step_expression(self) -> None:
        sched = CronSchedule("*/15 * * * *")
        self.assertTrue(sched.matches(dt.datetime(2026, 11, 20, 9, 30)))
        self.assertFalse(sched.matches(dt.datetime(2026, 11, 20, 9, 31)))


if __name__ == "__main__":
    unittest.main()
