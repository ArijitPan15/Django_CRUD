"""Small, dependency-free signed cursor pagination helpers.

Items must have unique positive integer IDs. Results are ordered by ID so inserts
with larger IDs do not shift an existing page boundary.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
from collections.abc import Mapping, Sequence
from typing import Any


class InvalidCursor(ValueError):
    """Raised when a cursor is malformed or its signature is invalid."""


def _validate_secret(secret: bytes) -> None:
    if not isinstance(secret, bytes) or len(secret) < 16:
        raise ValueError("secret must be bytes containing at least 16 bytes")


def encode_cursor(last_id: int, secret: bytes) -> str:
    """Return a URL-safe authenticated cursor for the last seen ID."""
    _validate_secret(secret)
    if isinstance(last_id, bool) or not isinstance(last_id, int) or last_id < 1:
        raise ValueError("last_id must be a positive integer")

    payload = json.dumps({"last_id": last_id}, separators=(",", ":")).encode()
    signature = hmac.new(secret, payload, hashlib.sha256).digest()
    token = base64.urlsafe_b64encode(payload + signature).rstrip(b"=")
    return token.decode("ascii")


def decode_cursor(token: str, secret: bytes) -> int:
    """Verify a cursor and return its last seen ID."""
    _validate_secret(secret)
    if not isinstance(token, str) or not token or len(token) > 512:
        raise InvalidCursor("cursor must be a non-empty string of at most 512 characters")
    try:
        padded = token.encode("ascii") + b"=" * (-len(token) % 4)
        raw = base64.b64decode(padded, altchars=b"-_", validate=True)
        if len(raw) <= hashlib.sha256().digest_size:
            raise ValueError
        payload, supplied_signature = raw[:-32], raw[-32:]
        expected_signature = hmac.new(secret, payload, hashlib.sha256).digest()
        if not hmac.compare_digest(supplied_signature, expected_signature):
            raise ValueError
        data = json.loads(payload)
        last_id = data["last_id"]
        if isinstance(last_id, bool) or not isinstance(last_id, int) or last_id < 1:
            raise ValueError
        return last_id
    except (ValueError, UnicodeError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise InvalidCursor("cursor is malformed or has an invalid signature") from exc


def paginate_by_id(
    items: Sequence[Mapping[str, Any]],
    *,
    page_size: int,
    secret: bytes,
    cursor: str | None = None,
) -> tuple[list[Mapping[str, Any]], str | None]:
    """Return an ID-ordered page and the next cursor, if another page exists."""
    _validate_secret(secret)
    if isinstance(page_size, bool) or not isinstance(page_size, int) or page_size < 1:
        raise ValueError("page_size must be a positive integer")

    rows = list(items)
    ids: list[int] = []
    for item in rows:
        if not isinstance(item, Mapping):
            raise ValueError("every item must be a mapping")
        item_id = item.get("id")
        if isinstance(item_id, bool) or not isinstance(item_id, int) or item_id < 1:
            raise ValueError("every item must have a positive integer id")
        ids.append(item_id)
    if len(ids) != len(set(ids)):
        raise ValueError("item IDs must be unique")

    last_id = decode_cursor(cursor, secret) if cursor is not None else 0
    ordered = sorted((item for item in rows if item["id"] > last_id), key=lambda item: item["id"])
    page = ordered[:page_size]
    next_cursor = encode_cursor(page[-1]["id"], secret) if len(ordered) > page_size else None
    return page, next_cursor
