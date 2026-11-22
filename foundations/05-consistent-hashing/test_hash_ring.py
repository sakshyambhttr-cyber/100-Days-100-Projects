"""Unit tests for ConsistentHashRing."""

import unittest

from hash_ring import ConsistentHashRing


class TestConsistentHashRing(unittest.TestCase):
    def test_empty_and_routing(self) -> None:
        ring = ConsistentHashRing(replicas=32)
        self.assertIsNone(ring.get_node("user:1"))
        ring.add_node("node-a")
        ring.add_node("node-b")
        self.assertIn(ring.get_node("user:1"), {"node-a", "node-b"})

    def test_minimal_remapping_when_removing_node(self) -> None:
        ring = ConsistentHashRing(replicas=50)
        for name in ("n1", "n2", "n3"):
            ring.add_node(name)
        before = {f"k-{i}": ring.get_node(f"k-{i}") for i in range(200)}
        ring.remove_node("n2")
        for key, prev_owner in before.items():
            if prev_owner != "n2":
                self.assertEqual(ring.get_node(key), prev_owner)


if __name__ == "__main__":
    unittest.main()
