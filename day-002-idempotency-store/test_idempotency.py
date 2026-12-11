import unittest

from idempotency import (
    EntryStatus,
    IdempotencyStore,
    PayloadMismatchError,
    RequestInFlightError,
    fingerprint_request,
)


class FakeClock:
    def __init__(self, initial: float = 100.0) -> None:
        self.now = initial

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class IdempotencyStoreTests(unittest.TestCase):
    def test_fingerprint_is_key_order_independent_and_method_normalized(self) -> None:
        fp1 = fingerprint_request("post", "/v1/charges", {"amount": 500, "currency": "USD"})
        fp2 = fingerprint_request("POST", "/v1/charges", {"currency": "USD", "amount": 500})
        fp3 = fingerprint_request("POST", "/v1/charges", {"amount": 600, "currency": "USD"})

        self.assertEqual(fp1, fp2)
        self.assertNotEqual(fp1, fp3)

    def test_begin_complete_and_replay(self) -> None:
        clock = FakeClock()
        store = IdempotencyStore(ttl_seconds=60.0, clock=clock)
        fp = fingerprint_request("POST", "/orders", {"item": "book"})

        first = store.begin("req-1", fp)
        self.assertFalse(first.is_replay)
        self.assertEqual(first.record.status, EntryStatus.IN_PROGRESS)

        completed = store.complete("req-1", {"order_id": 42})
        self.assertEqual(completed.status, EntryStatus.COMPLETED)
        self.assertEqual(completed.response, {"order_id": 42})

        replay = store.begin("req-1", fp)
        self.assertTrue(replay.is_replay)
        self.assertEqual(replay.record.response, {"order_id": 42})

    def test_in_flight_conflict_and_abort_recovery(self) -> None:
        clock = FakeClock()
        store = IdempotencyStore(ttl_seconds=60.0, clock=clock)
        fp = fingerprint_request("POST", "/payouts", {"id": 1})

        store.begin("req-2", fp)
        with self.assertRaises(RequestInFlightError):
            store.begin("req-2", fp)

        self.assertTrue(store.abort("req-2"))
        self.assertFalse(store.abort("req-2"))

        retried = store.begin("req-2", fp)
        self.assertFalse(retried.is_replay)

    def test_payload_mismatch_raises(self) -> None:
        clock = FakeClock()
        store = IdempotencyStore(ttl_seconds=60.0, clock=clock)
        fp_a = fingerprint_request("POST", "/transfers", {"amount": 100})
        fp_b = fingerprint_request("POST", "/transfers", {"amount": 200})

        store.begin("req-3", fp_a)
        with self.assertRaises(PayloadMismatchError):
            store.begin("req-3", fp_b)

        store.complete("req-3", {"status": "ok"})
        with self.assertRaises(PayloadMismatchError):
            store.begin("req-3", fp_b)

    def test_ttl_expiration_evicts_and_allows_reuse(self) -> None:
        clock = FakeClock(initial=10.0)
        store = IdempotencyStore(ttl_seconds=30.0, clock=clock)
        fp = fingerprint_request("POST", "/jobs", {"job": "sync"})

        store.begin("req-4", fp)
        store.complete("req-4", "done-v1")
        self.assertEqual(len(store), 1)

        clock.advance(29.9)
        self.assertTrue(store.begin("req-4", fp).is_replay)

        clock.advance(0.1)
        self.assertEqual(store.purge_expired(), 1)
        self.assertEqual(len(store), 0)

        reused = store.begin("req-4", fp)
        self.assertFalse(reused.is_replay)

    def test_execute_caches_success_and_aborts_on_exception(self) -> None:
        clock = FakeClock()
        store = IdempotencyStore(ttl_seconds=60.0, clock=clock)
        fp = fingerprint_request("POST", "/emails", {"to": "a@example.com"})
        calls = 0

        def flaky_handler() -> dict[str, str]:
            nonlocal calls
            calls += 1
            if calls == 1:
                raise ConnectionError("upstream timeout")
            return {"message_id": "msg-99"}

        with self.assertRaises(ConnectionError):
            store.execute("req-5", fp, flaky_handler)

        response, replayed = store.execute("req-5", fp, flaky_handler)
        self.assertFalse(replayed)
        self.assertEqual(response, {"message_id": "msg-99"})

        cached_response, replayed_again = store.execute("req-5", fp, flaky_handler)
        self.assertTrue(replayed_again)
        self.assertEqual(cached_response, {"message_id": "msg-99"})
        self.assertEqual(calls, 2)

    def test_validation_errors(self) -> None:
        with self.assertRaises(ValueError):
            IdempotencyStore(ttl_seconds=0)

        store = IdempotencyStore()
        with self.assertRaises(ValueError):
            store.begin("   ", "abc")
        with self.assertRaises(ValueError):
            store.begin("key-1", "")
        with self.assertRaises(KeyError):
            store.complete("missing", None)


if __name__ == "__main__":
    unittest.main()
