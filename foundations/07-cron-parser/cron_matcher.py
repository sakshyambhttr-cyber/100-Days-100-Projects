"""Lightweight 5-field cron expression parser and datetime matcher."""

from __future__ import annotations

import datetime as dt


def parse_field(expr: str, minimum: int, maximum: int) -> set[int]:
    """Expand a single cron field into matching integer values."""
    values: set[int] = set()
    for part in expr.split(","):
        if "/" in part:
            base, step_str = part.split("/", 1)
            step = int(step_str)
            if step <= 0:
                raise ValueError("step must be positive")
        else:
            base, step = part, 1

        if base == "*":
            start, end = minimum, maximum
        elif "-" in base:
            s_str, e_str = base.split("-", 1)
            start, end = int(s_str), int(e_str)
        else:
            start = end = int(base)
            if "/" in part:
                end = maximum

        if start < minimum or end > maximum or start > end:
            raise ValueError(f"range out of bounds: {part}")
        values.update(range(start, end + 1, step))
    return values


class CronSchedule:
    """Evaluates whether a datetime matches a 5-field cron expression."""

    def __init__(self, expression: str) -> None:
        fields = expression.split()
        if len(fields) != 5:
            raise ValueError("expected 5-field cron expression")
        self.minutes = parse_field(fields[0], 0, 59)
        self.hours = parse_field(fields[1], 0, 23)
        self.days = parse_field(fields[2], 1, 31)
        self.months = parse_field(fields[3], 1, 12)
        self.weekdays = parse_field(fields[4], 0, 6)

    def matches(self, when: dt.datetime) -> bool:
        cron_weekday = (when.weekday() + 1) % 7  # Sunday = 0
        return (
            when.minute in self.minutes
            and when.hour in self.hours
            and when.day in self.days
            and when.month in self.months
            and cron_weekday in self.weekdays
        )
