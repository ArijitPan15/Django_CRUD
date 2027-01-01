"""SQLite-backed idempotency-key storage for backend examples."""
from __future__ import annotations

import contextlib
import hashlib
import math
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


class IdempotencyConflict(ValueError):
    """Raised when a key is reused with a different request payload."""


@dataclass(frozen=True, slots=True)
class ClaimResult:
    """Outcome of an idempotency-key claim."""

    state: str
    response_status: int | None = None
    response_body: str | None = None


class IdempotencyStore:
    """Persist request fingerprints and completed responses in SQLite."""

    def __init__(self, database: str | Path, *, clock: Callable[[], float] = time.time, timeout: float = 5.0) -> None:
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be finite and positive")
        self.database = str(database)
        self.clock = clock
        self.timeout = float(timeout)
        with self._connection() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS idempotency_records (
                    key TEXT PRIMARY KEY,
                    request_hash TEXT NOT NULL,
                    response_status INTEGER,
                    response_body TEXT,
                    created_at REAL NOT NULL,
                    expires_at REAL NOT NULL
                )
            """)

    @contextlib.contextmanager
    def _connection(self):
        """Open, transact, and always close one SQLite connection."""
        with contextlib.closing(sqlite3.connect(self.database, timeout=self.timeout)) as db:
            db.execute(f"PRAGMA busy_timeout = {int(self.timeout * 1000)}")
            with db:
                yield db

    @staticmethod
    def _validate(key: str, payload: str | bytes, ttl: float) -> None:
        if not isinstance(key, str) or not key.strip() or len(key) > 255:
            raise ValueError("key must be 1-255 nonblank characters")
        if not isinstance(payload, (str, bytes)):
            raise TypeError("payload must be str or bytes")
        if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or not math.isfinite(ttl) or ttl <= 0:
            raise ValueError("ttl must be finite and positive")

    @staticmethod
    def _fingerprint(payload: str | bytes) -> str:
        raw = payload.encode("utf-8") if isinstance(payload, str) else payload
        return hashlib.sha256(raw).hexdigest()

    def claim(self, key: str, payload: str | bytes, ttl: float = 86400) -> ClaimResult:
        """Reserve a key, report in-progress work, or replay a stored response.

        The first caller receives claimed. Repeated callers receive in_progress
        until completion, then replay. Different payloads conflict.
        """
        self._validate(key, payload, ttl)
        now = self.clock()
        if not math.isfinite(now):
            raise ValueError("clock must return a finite timestamp")
        fingerprint = self._fingerprint(payload)

        with self._connection() as db:
            db.execute(
                "DELETE FROM idempotency_records WHERE key = ? AND expires_at <= ?",
                (key, now),
            )
            row = db.execute(
                "SELECT request_hash, response_status, response_body FROM idempotency_records WHERE key = ?",
                (key,),
            ).fetchone()
            if row is None:
                db.execute(
                    "INSERT INTO idempotency_records (key, request_hash, created_at, expires_at) VALUES (?, ?, ?, ?)",
                    (key, fingerprint, now, now + ttl),
                )
                return ClaimResult("claimed")

            existing_hash, status, body = row
            if existing_hash != fingerprint:
                raise IdempotencyConflict("idempotency key was used with a different request payload")
            if status is None:
                return ClaimResult("in_progress")
            return ClaimResult("replay", status, body)

    def complete(self, key: str, payload: str | bytes, status: int, body: str) -> bool:
        """Store a response once; return False for missing, expired, or completed keys."""
        self._validate(key, payload, 1)
        if isinstance(status, bool) or not isinstance(status, int) or not 100 <= status <= 599:
            raise ValueError("status must be an HTTP status code from 100 to 599")
        if not isinstance(body, str):
            raise TypeError("body must be str")
        now = self.clock()
        if not math.isfinite(now):
            raise ValueError("clock must return a finite timestamp")

        with self._connection() as db:
            cursor = db.execute(
                """UPDATE idempotency_records
                   SET response_status = ?, response_body = ?
                   WHERE key = ? AND request_hash = ?
                     AND expires_at > ? AND response_status IS NULL""",
                (status, body, key, self._fingerprint(payload), now),
            )
            return cursor.rowcount == 1
