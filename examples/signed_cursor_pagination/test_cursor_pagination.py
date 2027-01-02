import unittest

from cursor_pagination import InvalidCursor, decode_cursor, encode_cursor, paginate_by_id


SECRET = b"test-secret-with-at-least-16-bytes"


class CursorTests(unittest.TestCase):
    def test_round_trip(self):
        self.assertEqual(decode_cursor(encode_cursor(42, SECRET), SECRET), 42)

    def test_tampering_is_rejected(self):
        token = encode_cursor(42, SECRET)
        replacement = ("A" if token[0] != "A" else "B") + token[1:]
        with self.assertRaises(InvalidCursor):
            decode_cursor(replacement, SECRET)

    def test_wrong_secret_is_rejected(self):
        with self.assertRaises(InvalidCursor):
            decode_cursor(encode_cursor(3, SECRET), b"a-different-secret-123")

    def test_pages_are_stable_and_ordered(self):
        rows = [{"id": 5}, {"id": 1}, {"id": 4}, {"id": 2}, {"id": 3}]
        first, cursor = paginate_by_id(rows, page_size=2, secret=SECRET)
        second, next_cursor = paginate_by_id(
            rows + [{"id": 6}], page_size=2, secret=SECRET, cursor=cursor
        )
        third, final_cursor = paginate_by_id(
            rows + [{"id": 6}], page_size=2, secret=SECRET, cursor=next_cursor
        )
        self.assertEqual([x["id"] for x in first], [1, 2])
        self.assertEqual([x["id"] for x in second], [3, 4])
        self.assertEqual([x["id"] for x in third], [5, 6])
        self.assertIsNone(final_cursor)

    def test_invalid_page_size(self):
        for value in (0, -1, True, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                paginate_by_id([], page_size=value, secret=SECRET)

    def test_duplicate_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            paginate_by_id([{"id": 1}, {"id": 1}], page_size=1, secret=SECRET)

    def test_bad_secret_is_rejected(self):
        with self.assertRaises(ValueError):
            encode_cursor(1, b"short")


if __name__ == "__main__":
    unittest.main()
