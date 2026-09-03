"""Detect schedule conflicts and find free slots within a working window."""

from __future__ import annotations

Slot = tuple[int, int]  # minutes since midnight


def has_conflict(bookings: list[Slot]) -> bool:
    ordered = sorted(bookings)
    for i in range(1, len(ordered)):
        if ordered[i][0] < ordered[i - 1][1]:
            return True
    return False


def free_slots(bookings: list[Slot], day_start: int, day_end: int) -> list[Slot]:
    ordered = sorted(bookings)
    cur = day_start
    free: list[Slot] = []
    for start, end in ordered:
        if start > cur:
            free.append((cur, min(start, day_end)))
        cur = max(cur, end)
        if cur >= day_end:
            break
    if cur < day_end:
        free.append((cur, day_end))
    return free
