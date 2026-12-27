# Python TCP Socket Message Framing

TCP is a byte stream, not a message protocol. One call to `send` does not
correspond to one call to `recv`, so applications need a framing rule to
identify message boundaries.

This example uses a four-byte unsigned integer in network byte order
(big-endian), followed by the payload:

```
+----------------------+----------------------+
| payload length (4 B) | payload (N bytes)    |
+----------------------+----------------------+
```

## Features

- Handles partial reads with a receive loop.
- Uses `sendall` to handle partial writes.
- Supports empty messages and bytes-like payloads.
- Rejects oversized frames before allocating or reading their body.
- Raises `EOFError` when a peer closes mid-frame.
- Uses only the Python standard library.

## Run the tests

Python 3.10 or newer is recommended. From this directory:

```bash
python -m unittest -v
```

The tests use `socket.socketpair()`; no network service or external package
is required.

## Example

```python
import socket
from framing import send_message, receive_message

with socket.create_connection(("127.0.0.1", 9000), timeout=5) as connection:
    send_message(connection, b"hello")
    reply = receive_message(connection)
    print(reply.decode("utf-8"))
```

The peer on port 9000 must implement the same four-byte length prefix.

## Important operational notes

- TCP connection timeouts and lifecycle remain the caller's responsibility.
- The default maximum payload is 1 MiB. Choose a limit appropriate for the
  application and enforce it on both peers.
- This is a framing primitive, not encryption or authentication. Use TLS and
  application-level authorization when handling sensitive data.
- A socket timeout or other I/O error is allowed to propagate to the caller.
