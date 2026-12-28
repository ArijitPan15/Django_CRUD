"""Thread-safe token-bucket rate limiter using a monotonic clock."""
from __future__ import annotations

import math
import threading
import time
from typing import Callable


class TokenBucket:
    """Process-local token bucket with continuous refill.

    The injected clock makes behavior deterministic in tests. Production
    callers should normally use the default monotonic clock.
    """

    def __init__(self, capacity: float, refill_rate: float, *, clock: Callable[[], float] = time.monotonic) -> None:
        self._validate_positive_finite("capacity", capacity)
        self._validate_positive_finite("refill_rate", refill_rate)
        self._capacity = float(capacity)
        self._refill_rate = float(refill_rate)
        self._clock = clock
        self._tokens = float(capacity)
        self._updated_at = clock()
        self._lock = threading.Lock()

    @staticmethod
    def _validate_positive_finite(name: str, value: float) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be a number")
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and greater than zero")

    def _refill(self, now: float) -> None:
        elapsed = max(0.0, now - self._updated_at)
        self._tokens = min(self._capacity, self._tokens + elapsed * self._refill_rate)
        self._updated_at = max(self._updated_at, now)

    def try_acquire(self, tokens: float = 1) -> bool:
        """Consume tokens if available; return False without blocking otherwise."""
        self._validate_positive_finite("tokens", tokens)
        if tokens > self._capacity:
            raise ValueError("tokens cannot exceed bucket capacity")
        with self._lock:
            self._refill(self._clock())
            if self._tokens < tokens:
                return False
            self._tokens -= tokens
            return True

    def retry_after(self, tokens: float = 1) -> float:
        """Return seconds until the requested tokens are available."""
        self._validate_positive_finite("tokens", tokens)
        if tokens > self._capacity:
            raise ValueError("tokens cannot exceed bucket capacity")
        with self._lock:
            self._refill(self._clock())
            return max(0.0, tokens - self._tokens) / self._refill_rate

    @property
    def available_tokens(self) -> float:
        """Return the current token balance after applying elapsed refill."""
        with self._lock:
            self._refill(self._clock())
            return self._tokens
