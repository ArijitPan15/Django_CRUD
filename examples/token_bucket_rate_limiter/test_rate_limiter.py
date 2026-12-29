import unittest
from concurrent.futures import ThreadPoolExecutor

from rate_limiter import TokenBucket


class FakeClock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class TokenBucketTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.bucket = TokenBucket(5, 2, clock=self.clock)

    def test_starts_full(self):
        self.assertEqual(self.bucket.available_tokens, 5)

    def test_consumes_available_tokens(self):
        self.assertTrue(self.bucket.try_acquire(3))
        self.assertEqual(self.bucket.available_tokens, 2)

    def test_rejects_when_empty(self):
        self.assertTrue(self.bucket.try_acquire(5))
        self.assertFalse(self.bucket.try_acquire())

    def test_refills_at_configured_rate(self):
        self.bucket.try_acquire(5)
        self.clock.advance(1.5)
        self.assertAlmostEqual(self.bucket.available_tokens, 3)

    def test_refill_never_exceeds_capacity(self):
        self.clock.advance(100)
        self.assertEqual(self.bucket.available_tokens, 5)

    def test_retry_after_reports_wait(self):
        self.bucket.try_acquire(5)
        self.clock.advance(1)
        self.assertAlmostEqual(self.bucket.retry_after(3), 1)

    def test_fractional_token_cost(self):
        self.assertTrue(self.bucket.try_acquire(0.5))
        self.assertAlmostEqual(self.bucket.available_tokens, 4.5)

    def test_invalid_capacity_and_rate(self):
        for value in (0, -1, float("inf"), float("nan"), True):
            with self.subTest(value=value):
                with self.assertRaises((TypeError, ValueError)):
                    TokenBucket(value, 1)
                with self.assertRaises((TypeError, ValueError)):
                    TokenBucket(1, value)

    def test_invalid_token_cost(self):
        for value in (0, -1, float("inf"), float("nan"), True, 6):
            with self.subTest(value=value):
                with self.assertRaises((TypeError, ValueError)):
                    self.bucket.try_acquire(value)

    def test_clock_moving_backwards_does_not_create_tokens(self):
        self.bucket.try_acquire(2)
        self.clock.now -= 10
        self.assertEqual(self.bucket.available_tokens, 3)

    def test_concurrent_requests_never_overdraw_bucket(self):
        bucket = TokenBucket(10, 1)

        def acquire_one(_):
            return bucket.try_acquire()

        with ThreadPoolExecutor(max_workers=32) as executor:
            results = list(executor.map(acquire_one, range(500)))

        self.assertEqual(sum(results), 10)
        self.assertEqual(bucket.available_tokens, 0)


if __name__ == "__main__":
    unittest.main()
