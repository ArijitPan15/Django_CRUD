"""Regression tests for the SQLite idempotency store."""
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from idempotency_store import ClaimResult, IdempotencyConflict, IdempotencyStore


class FakeTime:
    def __init__(self):
        self.value = 100.0

    def __call__(self):
        return self.value


class IdempotencyStoreTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.clock = FakeTime()
        self.store = IdempotencyStore(Path(self.directory.name) / "keys.sqlite3", clock=self.clock)

    def test_first_claim_and_in_progress(self):
        self.assertEqual(self.store.claim("req-1", "payload").state, "claimed")
        self.assertEqual(self.store.claim("req-1", "payload").state, "in_progress")

    def test_payload_mismatch_conflicts(self):
        self.store.claim("req-1", "first")
        with self.assertRaises(IdempotencyConflict):
            self.store.claim("req-1", "second")

    def test_completed_request_replays_response(self):
        self.store.claim("req-1", "payload")
        self.assertTrue(self.store.complete("req-1", "payload", 201, '{"id":7}'))
        self.assertEqual(self.store.claim("req-1", "payload"), ClaimResult("replay", 201, '{"id":7}'))

    def test_complete_only_once(self):
        self.store.claim("req-1", "payload")
        self.assertTrue(self.store.complete("req-1", "payload", 200, "ok"))
        self.assertFalse(self.store.complete("req-1", "payload", 200, "again"))

    def test_expired_key_can_be_claimed_again(self):
        self.store.claim("req-1", "payload", ttl=5)
        self.clock.value += 5
        self.assertEqual(self.store.claim("req-1", "new payload").state, "claimed")

    def test_wrong_payload_cannot_complete(self):
        self.store.claim("req-1", "payload")
        self.assertFalse(self.store.complete("req-1", "different", 200, "no"))

    def test_validation(self):
        for key in ("", "  ", "x" * 256):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.store.claim(key, "p")
        for ttl in (0, -1, float("nan"), float("inf"), True):
            with self.subTest(ttl=ttl), self.assertRaises(ValueError):
                self.store.claim("k", "p", ttl)
        with self.assertRaises(TypeError):
            self.store.claim("k", object())
        with self.assertRaises(ValueError):
            self.store.complete("k", "p", 99, "x")
        with self.assertRaises(TypeError):
            self.store.complete("k", "p", 200, b"x")

    def test_concurrent_claim_has_one_owner(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            states = list(pool.map(lambda _: self.store.claim("shared", "same").state, range(16)))
        self.assertEqual(states.count("claimed"), 1)
        self.assertEqual(states.count("in_progress"), 15)

    def test_text_and_equivalent_utf8_bytes_share_fingerprint(self):
        self.store.claim("req-1", "payload")
        self.assertEqual(self.store.claim("req-1", b"payload").state, "in_progress")


if __name__ == "__main__":
    unittest.main()
