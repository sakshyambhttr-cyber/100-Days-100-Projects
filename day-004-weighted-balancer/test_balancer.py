import threading
import unittest

from balancer import BackendStatus, NoHealthyBackendError, WeightedBalancer


class FakeClock:
    def __init__(self, initial: float = 0.0) -> None:
        self.now = initial

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class WeightedBalancerTests(unittest.TestCase):
    def test_smooth_weighted_sequence(self) -> None:
        balancer = WeightedBalancer({"a": 5, "b": 1, "c": 1})
        sequence = [balancer.next_backend() for _ in range(7)]
        self.assertEqual(sequence, ["a", "a", "b", "a", "c", "a", "a"])

        second_cycle = [balancer.next_backend() for _ in range(7)]
        self.assertEqual(second_cycle, ["a", "a", "b", "a", "c", "a", "a"])

    def test_validation_and_unknown_backend_errors(self) -> None:
        with self.assertRaises(ValueError):
            WeightedBalancer(failure_threshold=0)
        with self.assertRaises(ValueError):
            WeightedBalancer(cooldown_seconds=-1.0)

        balancer = WeightedBalancer()
        with self.assertRaises(NoHealthyBackendError):
            balancer.next_backend()

        for bad_name in ("", "   "):
            with self.assertRaises(ValueError):
                balancer.add_backend(bad_name, 1)

        with self.assertRaises(ValueError):
            balancer.add_backend("api-1", 0)

        balancer.add_backend("api-1", 2)
        with self.assertRaises(ValueError):
            balancer.add_backend("api-1", 3)

        with self.assertRaises(KeyError):
            balancer.record_failure("missing")
        with self.assertRaises(KeyError):
            balancer.record_success("missing")
        with self.assertRaises(KeyError):
            balancer.update_weight("missing", 5)

    def test_dynamic_membership_and_weight_updates(self) -> None:
        balancer = WeightedBalancer([("a", 1), ("b", 1)])
        balancer.add_backend("c", 2)
        self.assertEqual(balancer.backends(), ["a", "b", "c"])

        balancer.update_weight("a", 3)
        counts = {"a": 0, "b": 0, "c": 0}
        for _ in range(60):
            counts[balancer.next_backend()] += 1
        self.assertEqual(counts, {"a": 30, "b": 10, "c": 20})

        self.assertTrue(balancer.remove_backend("b"))
        self.assertFalse(balancer.remove_backend("b"))
        self.assertEqual(balancer.backends(), ["a", "c"])

    def test_passive_health_trip_and_success_reset(self) -> None:
        clock = FakeClock()
        balancer = WeightedBalancer(
            {"primary": 3, "backup": 1},
            failure_threshold=3,
            cooldown_seconds=10.0,
            clock=clock,
        )

        self.assertFalse(balancer.record_failure("primary"))
        self.assertFalse(balancer.record_failure("primary"))
        balancer.record_success("primary")
        self.assertEqual(balancer.healthy_backends(), ["primary", "backup"])

        self.assertFalse(balancer.record_failure("primary"))
        self.assertFalse(balancer.record_failure("primary"))
        self.assertTrue(balancer.record_failure("primary"))

        self.assertEqual(balancer.healthy_backends(), ["backup"])
        self.assertEqual([balancer.next_backend() for _ in range(3)], ["backup", "backup", "backup"])

        balancer.mark_unhealthy("backup")
        with self.assertRaises(NoHealthyBackendError):
            balancer.next_backend()

    def test_cooldown_recovery_and_manual_restore(self) -> None:
        clock = FakeClock(100.0)
        balancer = WeightedBalancer(
            {"a": 2, "b": 1},
            failure_threshold=2,
            cooldown_seconds=15.0,
            clock=clock,
        )

        balancer.record_failure("a")
        self.assertTrue(balancer.record_failure("a"))
        self.assertEqual(balancer.healthy_backends(), ["b"])

        clock.advance(14.9)
        self.assertEqual(balancer.healthy_backends(), ["b"])

        clock.advance(0.1)
        self.assertEqual(balancer.healthy_backends(), ["a", "b"])
        picks = [balancer.next_backend() for _ in range(3)]
        self.assertEqual(picks.count("a"), 2)
        self.assertEqual(picks.count("b"), 1)

        balancer.mark_unhealthy("b", cooldown_seconds=60.0)
        self.assertEqual(balancer.healthy_backends(), ["a"])
        balancer.mark_healthy("b")
        self.assertEqual(balancer.healthy_backends(), ["a", "b"])

        snap = {s.name: s for s in balancer.snapshot()}
        self.assertEqual(
            snap["b"],
            BackendStatus(name="b", weight=1, current_weight=0, healthy=True, consecutive_failures=0),
        )

    def test_concurrent_selection_is_thread_safe(self) -> None:
        balancer = WeightedBalancer({"n1": 3, "n2": 2, "n3": 1})
        results: list[str] = []
        lock = threading.Lock()

        def worker() -> None:
            local = [balancer.next_backend() for _ in range(50)]
            with lock:
                results.extend(local)

        threads = [threading.Thread(target=worker) for _ in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=2.0)

        self.assertEqual(len(results), 300)
        self.assertEqual(results.count("n1"), 150)
        self.assertEqual(results.count("n2"), 100)
        self.assertEqual(results.count("n3"), 50)

    def test_next_n_and_reset_health(self) -> None:
        balancer = WeightedBalancer({"a": 5, "b": 1, "c": 1}, failure_threshold=1)
        self.assertEqual(balancer.next_n(0), [])
        self.assertEqual(balancer.next_n(7), ["a", "a", "b", "a", "c", "a", "a"])

        with self.assertRaises(ValueError):
            balancer.next_n(-1)

        balancer.record_failure("a")
        balancer.record_failure("b")
        self.assertEqual(balancer.healthy_backends(), ["c"])

        balancer.reset_health("a")
        self.assertEqual(balancer.healthy_backends(), ["a", "c"])

        balancer.reset_health()
        self.assertEqual(balancer.healthy_backends(), ["a", "b", "c"])
        for status in balancer.snapshot():
            self.assertTrue(status.healthy)
            self.assertEqual(status.consecutive_failures, 0)
            self.assertEqual(status.current_weight, 0)

        with self.assertRaises(KeyError):
            balancer.reset_health("missing")


if __name__ == "__main__":
    unittest.main()
