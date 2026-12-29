# Thread-safe Token Bucket Rate Limiter

A dependency-free Python example of the token-bucket algorithm commonly used for API throttling and request quotas.

## Features

- Continuous refill using a monotonic clock.
- Thread-safe token consumption with a lock.
- Non-blocking try_acquire operation.
- retry_after estimate for HTTP 429 responses.
- Injectable clock for deterministic tests.
- Validation of capacities, refill rates, and token costs.

## Run the tests

From this directory:

```bash
python -m unittest -v
```

## Example

```python
from rate_limiter import TokenBucket

limiter = TokenBucket(capacity=10, refill_rate=2)
if limiter.try_acquire():
    print("Process request")
else:
    print(f"Retry in {limiter.retry_after():.2f} seconds")
```

## Algorithm

The bucket starts with capacity tokens. Before each read or consume operation, elapsed time adds elapsed_seconds multiplied by refill_rate tokens, capped at capacity. A request succeeds only when enough tokens exist.

## Limitations

This limiter is process-local. Multiple application workers each maintain separate buckets. Distributed quotas require shared atomic state, such as Redis with a Lua script or another transactional primitive. It does not sleep or queue callers; applications decide how to handle rejected requests.
