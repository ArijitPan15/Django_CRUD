"""Small, JSON-serializable tasks executed by a Celery worker."""

from celery_app import app


@app.task(name="tasks.add_numbers")
def add_numbers(left: int, right: int) -> int:
    """Return the sum of two integers in the background worker."""
    if isinstance(left, bool) or not isinstance(left, int):
        raise TypeError("left must be an integer")
    if isinstance(right, bool) or not isinstance(right, int):
        raise TypeError("right must be an integer")
    return left + right
