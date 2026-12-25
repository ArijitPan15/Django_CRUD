# Celery + Redis task queue

A small, independent example showing how a Python application submits work to a Celery worker through Redis. It does not change the parent Django project's settings, URLs, or dependencies.

## Flow

1. The application calls `enqueue_add(4, 5)`.
2. The helper validates input and publishes a JSON-serializable task.
3. Redis stores the broker message.
4. A Celery worker consumes the message and executes `add_numbers`.
5. The result is stored in the configured Redis result backend.

## Run with Docker Compose

From this directory:

```bash
docker compose up --build
```

In another terminal, submit a task:

```bash
docker compose run --rm worker python -c "from service import enqueue_add; print(enqueue_add(4, 5).id)"
```

The command prints the task ID; the worker logs show execution. To inspect a result from Python, create an `AsyncResult(task_id, app=app)` and call `get(timeout=10)` after the worker has completed it.

## Run unit tests

The tests use Celery's local task execution and mocks, so Redis is not required:

```python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

## Configuration

- `CELERY_BROKER_URL`: message broker URL (default: `redis://redis:6379/0`).
- `CELERY_RESULT_BACKEND`: result storage URL (default: `redis://redis:6379/1`).

For local execution outside Compose, set both variables to `redis://localhost:6379/...` and start Redis separately. Do not expose Redis publicly without authentication and network controls.

## Production notes

This is a teaching example, not a production deployment. Add task time limits, monitoring, secret management, broker authentication/TLS, idempotency for retried tasks, and an explicit result-retention policy before production use. Avoid calling `AsyncResult.get()` inside another Celery task because it can block workers.
