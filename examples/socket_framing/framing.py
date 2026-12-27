"""Length-prefixed message framing for TCP byte streams.

The wire format is a four-byte unsigned network-order length followed by
exactly that many payload bytes. This module deliberately does not create
sockets or choose a transport; callers own connection lifecycle and timeouts.
"""
from __future__ import annotations

import socket
import struct

_HEADER = struct.Struct("!I")
DEFAULT_MAX_MESSAGE_SIZE = 1_048_576


def _validate_limit(max_size: int) -> None:
    if isinstance(max_size, bool) or not isinstance(max_size, int) or max_size < 0:
        raise ValueError("max_size must be a non-negative integer")
    if max_size > 0xFFFFFFFF:
        raise ValueError("max_size cannot exceed the 32-bit frame limit")


def _recv_exact(sock: socket.socket, size: int) -> bytes:
    """Read exactly size bytes or raise EOFError if the peer closes early."""
    chunks = bytearray()
    while len(chunks) < size:
        chunk = sock.recv(size - len(chunks))
        if not chunk:
            raise EOFError(
                f"connection closed after {len(chunks)} of {size} expected bytes"
            )
        chunks.extend(chunk)
    return bytes(chunks)


def send_message(
    sock: socket.socket,
    payload: bytes | bytearray | memoryview,
    *,
    max_size: int = DEFAULT_MAX_MESSAGE_SIZE,
) -> None:
    """Send one complete frame; socket.sendall handles partial writes."""
    _validate_limit(max_size)
    if not isinstance(payload, (bytes, bytearray, memoryview)):
        raise TypeError("payload must be bytes-like")

    body = bytes(payload)
    if len(body) > max_size:
        raise ValueError(f"payload exceeds maximum size of {max_size} bytes")

    sock.sendall(_HEADER.pack(len(body)) + body)


def receive_message(
    sock: socket.socket,
    *,
    max_size: int = DEFAULT_MAX_MESSAGE_SIZE,
) -> bytes:
    """Receive one frame, rejecting oversized lengths before reading its body."""
    _validate_limit(max_size)
    (length,) = _HEADER.unpack(_recv_exact(sock, _HEADER.size))
    if length > max_size:
        raise ValueError(f"frame length {length} exceeds maximum size of {max_size}")
    return _recv_exact(sock, length)
