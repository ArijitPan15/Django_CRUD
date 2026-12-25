"""Application-facing helpers for submitting background work."""

from tasks import add_numbers


def enqueue_add(left: int, right: int):
    """Validate input and enqueue addition without waiting for its result."""
    if isinstance(left, bool) or not isinstance(left, int):
        raise TypeError("left must be an integer")
    if isinstance(right, bool) or not isinstance(right, int):
        raise TypeError("right must be an integer")
    return add_numbers.delay(left, right)
