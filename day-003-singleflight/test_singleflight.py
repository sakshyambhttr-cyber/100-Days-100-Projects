import threading
import unittest

from singleflight import FlightResult, FlightStats, SingleflightGroup


class SingleflightGroupTests(unittest.TestCase):
    def test_single_execution_returns_unshared_result(self) -> None:
        group = SingleflightGroup()
        result = group.do("user:1", lambda: {"id": 1})

        self.assertEqual(result, FlightResult(value={"id": 1}, shared=False, waiters=1))
        self.assertEqual(group.stats(), FlightStats(executed=1, coalesced=0, errors=0))
        self.assertFalse(group.is_in_flight("user:1"))

    def test_rejects_blank_key(self) -> None:
        group = SingleflightGroup()
        for bad_key in ("", "   "):
            with self.assertRaises(ValueError):
                group.do(bad_key, lambda: 1)

    def test_coalesces_concurrent_callers_for_same_key(self) -> None:
        group = SingleflightGroup()
        started = threading.Event()
        release = threading.Event()
        executions = 0
        count_lock = threading.Lock()

        def work() -> str:
            nonlocal executions
            with count_lock:
                executions += 1
            started.set()
            release.wait(timeout=2.0)
            return "computed"

        results: list[FlightResult[str]] = []
        results_lock = threading.Lock()

        def worker() -> None:
            res = group.do("item:42", work)
            with results_lock:
                results.append(res)

        leader = threading.Thread(target=worker)
        leader.start()
        self.assertTrue(started.wait(timeout=2.0))
        self.assertTrue(group.is_in_flight("item:42"))
        self.assertEqual(group.active_keys(), ["item:42"])

        followers = [threading.Thread(target=worker) for _ in range(3)]
        for t in followers:
            t.start()

        # Spin briefly until all 3 followers are registered on the active flight.
        while group.stats().coalesced < 3:
            pass

        release.set()
        leader.join(timeout=2.0)
        for t in followers:
            t.join(timeout=2.0)

        self.assertEqual(executions, 1)
        self.assertEqual(len(results), 4)
        self.assertTrue(all(r.value == "computed" for r in results))
        self.assertTrue(all(r.shared is True for r in results))
        self.assertTrue(all(r.waiters == 4 for r in results))
        self.assertEqual(group.stats(), FlightStats(executed=1, coalesced=3, errors=0))
        self.assertEqual(group.active_keys(), [])

    def test_different_keys_run_independently(self) -> None:
        group = SingleflightGroup()
        a_started = threading.Event()
        b_started = threading.Event()
        release = threading.Event()

        def work_a() -> str:
            a_started.set()
            release.wait(timeout=2.0)
            return "a"

        def work_b() -> str:
            b_started.set()
            release.wait(timeout=2.0)
            return "b"

        out: dict[str, str] = {}
        t_a = threading.Thread(target=lambda: out.__setitem__("a", group.do("a", work_a).value))
        t_b = threading.Thread(target=lambda: out.__setitem__("b", group.do("b", work_b).value))
        t_a.start()
        t_b.start()

        self.assertTrue(a_started.wait(timeout=2.0))
        self.assertTrue(b_started.wait(timeout=2.0))
        self.assertCountEqual(group.active_keys(), ["a", "b"])

        release.set()
        t_a.join(timeout=2.0)
        t_b.join(timeout=2.0)

        self.assertEqual(out, {"a": "a", "b": "b"})
        self.assertEqual(group.stats(), FlightStats(executed=2, coalesced=0, errors=0))

    def test_propagates_error_to_all_waiters_and_clears_flight(self) -> None:
        group = SingleflightGroup()
        started = threading.Event()
        release = threading.Event()

        def failing_work() -> None:
            started.set()
            release.wait(timeout=2.0)
            raise RuntimeError("upstream failed")

        errors: list[BaseException] = []
        err_lock = threading.Lock()

        def worker() -> None:
            try:
                group.do("bad", failing_work)
            except RuntimeError as exc:
                with err_lock:
                    errors.append(exc)

        t1 = threading.Thread(target=worker)
        t2 = threading.Thread(target=worker)
        t1.start()
        self.assertTrue(started.wait(timeout=2.0))
        t2.start()

        while group.stats().coalesced < 1:
            pass

        release.set()
        t1.join(timeout=2.0)
        t2.join(timeout=2.0)

        self.assertEqual(len(errors), 2)
        self.assertTrue(all(str(e) == "upstream failed" for e in errors))
        self.assertEqual(group.stats(), FlightStats(executed=1, coalesced=1, errors=1))
        self.assertFalse(group.is_in_flight("bad"))

        recovery = group.do("bad", lambda: "ok")
        self.assertEqual(recovery.value, "ok")
        self.assertFalse(recovery.shared)

    def test_forget_allows_new_flight_before_current_finishes(self) -> None:
        group = SingleflightGroup()
        first_started = threading.Event()
        first_release = threading.Event()

        def slow_first() -> str:
            first_started.set()
            first_release.wait(timeout=2.0)
            return "first"

        first_out: list[str] = []
        t1 = threading.Thread(target=lambda: first_out.append(group.do("k", slow_first).value))
        t1.start()
        self.assertTrue(first_started.wait(timeout=2.0))

        self.assertTrue(group.forget("k"))
        self.assertFalse(group.forget("k"))
        self.assertFalse(group.is_in_flight("k"))

        second = group.do("k", lambda: "second")
        self.assertEqual(second, FlightResult(value="second", shared=False, waiters=1))

        first_release.set()
        t1.join(timeout=2.0)
        self.assertEqual(first_out, ["first"])

    def test_sequential_calls_do_not_share_results_and_stats_reset(self) -> None:
        group = SingleflightGroup()
        calls = 0

        def next_val() -> int:
            nonlocal calls
            calls += 1
            return calls

        r1 = group.do("seq", next_val)
        r2 = group.do("seq", next_val)

        self.assertEqual(r1.value, 1)
        self.assertEqual(r2.value, 2)
        self.assertFalse(r1.shared)
        self.assertFalse(r2.shared)

        group.reset_stats()
        self.assertEqual(group.stats(), FlightStats(executed=0, coalesced=0, errors=0))


if __name__ == "__main__":
    unittest.main()
