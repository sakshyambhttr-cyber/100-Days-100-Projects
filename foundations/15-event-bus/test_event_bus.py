"""Unit tests for EventBus."""

import unittest

from event_bus import EventBus


class TestEventBus(unittest.TestCase):
    def test_publish_once_and_unsubscribe(self) -> None:
        bus = EventBus()
        seen: list[str] = []
        once_seen: list[str] = []

        unsub = bus.subscribe("job.done", seen.append)
        bus.subscribe("job.done", once_seen.append, once=True)

        self.assertEqual(bus.publish("job.done", "first"), 2)
        self.assertEqual(bus.publish("job.done", "second"), 1)
        unsub()
        self.assertEqual(bus.publish("job.done", "third"), 0)

        self.assertEqual(seen, ["first", "second"])
        self.assertEqual(once_seen, ["first"])


if __name__ == "__main__":
    unittest.main()
