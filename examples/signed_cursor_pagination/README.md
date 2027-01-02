# Signed cursor pagination

A dependency-free Python example of keyset pagination using positive integer
IDs and HMAC-SHA256 authenticated cursors.

## Run tests

```bash
python -m unittest -v
```

## Example

```python
from cursor_pagination import paginate_by_id

secret = b"replace-this-with-a-random-secret-of-at-least-16-bytes"
rows = [{"id": 8}, {"id": 2}, {"id": 5}]
page, next_cursor = paginate_by_id(rows, page_size=2, secret=secret)
print(page)  # IDs 2 and 5
```

Pass the returned cursor into the next call to retrieve subsequent records.
Keep the secret on the server, outside source control, and rotate it deliberately:
changing it invalidates previously issued cursors.

## Design notes

- Keyset pagination avoids offset drift when new, higher-ID rows are inserted.
- HMAC authenticates cursor contents; it does not encrypt them.
- IDs must be unique positive integers and remain stable.
- For database-backed APIs, apply the cursor predicate and ordering in SQL
  (for example, `WHERE id > ? ORDER BY id LIMIT ?`) rather than loading
  the entire table into memory as this teaching helper does.
- A cursor is not an authorization token. Always apply the caller's normal
  access-control and filtering rules independently.
