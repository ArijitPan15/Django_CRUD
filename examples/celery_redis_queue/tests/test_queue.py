"""Unit tests that do not require a running Redis server."""

import unittest
from unittest.mock import patch

from service import enqueue_add
from tasks import add_numbers


class AddNumbersTaskTests(unittest.TestCase):
    def test_task_returns_sum(self):
        result = add_numbers.apply(args=(12, 30), throw=True)
        self.assertEqual(result.get(), 42)

    def test_task_rejects_boolean_input(self):
        result = add_numbers.apply(args=(True, 2), throw=False)
        self.assertIsInstance(result.result, TypeError)


class EnqueueAddTests(unittest.TestCase):
    @patch("service.add_numbers.delay")
    def test_enqueues_without_waiting(self, delay):
        enqueue_add(4, 5)
        delay.assert_called_once_with(4, 5)

    def test_rejects_non_integer_input(self):
        with self.assertRaises(TypeError):
            enqueue_add("4", 5)

    def test_rejects_boolean_input(self):
        with self.assertRaises(TypeError):
            enqueue_add(False, 5)


if __name__ == "__main__":
    unittest.main()
