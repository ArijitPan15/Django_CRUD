"""Tests for the TCP message framing helpers."""
import socket
import struct
import unittest

from framing import receive_message, send_message


class SocketFramingTests(unittest.TestCase):
    def setUp(self):
        self.reader, self.writer = socket.socketpair()
        self.addCleanup(self.reader.close)
        self.addCleanup(self.writer.close)

    def test_round_trip(self):
        send_message(self.writer, b"hello")
        self.assertEqual(receive_message(self.reader), b"hello")

    def test_empty_payload(self):
        send_message(self.writer, b"")
        self.assertEqual(receive_message(self.reader), b"")

    def test_bytearray_payload(self):
        send_message(self.writer, bytearray(b"abc"))
        self.assertEqual(receive_message(self.reader), b"abc")

    def test_rejects_oversized_outgoing_payload(self):
        with self.assertRaises(ValueError):
            send_message(self.writer, b"1234", max_size=3)

    def test_rejects_oversized_incoming_frame_before_body(self):
        self.writer.sendall(struct.pack("!I", 100))
        with self.assertRaisesRegex(ValueError, "exceeds maximum"):
            receive_message(self.reader, max_size=10)

    def test_truncated_header_raises_eof(self):
        self.writer.sendall(b"\x00\x00")
        self.writer.close()
        with self.assertRaises(EOFError):
            receive_message(self.reader)

    def test_truncated_payload_raises_eof(self):
        self.writer.sendall(struct.pack("!I", 5) + b"ab")
        self.writer.close()
        with self.assertRaises(EOFError):
            receive_message(self.reader)

    def test_invalid_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            receive_message(self.reader, max_size=-1)
        with self.assertRaises(ValueError):
            send_message(self.writer, b"x", max_size=True)

    def test_non_bytes_payload_is_rejected(self):
        with self.assertRaises(TypeError):
            send_message(self.writer, "not bytes")


if __name__ == "__main__":
    unittest.main()
