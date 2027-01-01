# SQLite Idempotency-Key Store

A dependency-free backend example that reserves an idempotency key, detects
payload mismatches, and replays a completed response. SQLite transactions
coordinate claims across processes sharing the same database file.

## Requirements

- Python 3.10+
- SQLite (included with supported Python builds)
- No third-party packages

## Run tests

    python -m unittest -v

## Example

    from idempotency_store import IdempotencyStore

    store = IdempotencyStore("requests.sqlite3")
    result = store.claim("payment-req-123", '{"amount":500}')

    if result.state == "claimed":
        # Perform the application operation.
        store.complete("payment-req-123", '{"amount":500}', 201, '{"payment_id":"pay_1"}')
    elif result.state == "replay":
        print(result.response_status, result.response_body)
    elif result.state == "in_progress":
        print("Request is already being processed")

## Semantics and limitations

- The first matching request receives claimed; repeated requests receive
  in_progress until a response is saved, then receive replay.
- Reusing a key with a different payload raises IdempotencyConflict.
- Keys expire after the requested TTL and may then be claimed again.
- SQLite write transactions and a configurable busy timeout serialize claims.
  All workers must use the same database file.
- A crash after claiming but before completing leaves an in-progress record
  until its TTL expires.
- This does not guarantee exactly-once external side effects. For stronger
  application guarantees, coordinate the idempotency record and business
  changes in the same database transaction, or use an outbox/recovery design.
- Response bodies are stored as text; this is intended for small educational
  responses, not large binary payloads.
- Use a persistent local filesystem with SQLite locking semantics. Do not
  assume arbitrary network filesystems provide safe SQLite coordination.

This is an educational primitive, not a drop-in payment or authentication system.
