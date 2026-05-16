import socket
import unittest

from app import find_available_port, has_upload_filename


class ServerTests(unittest.TestCase):
    def test_find_available_port_skips_bound_port(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            sock.listen()
            occupied_port = sock.getsockname()[1]

            selected = find_available_port("127.0.0.1", occupied_port, attempts=2)

        self.assertEqual(selected, occupied_port + 1)

    def test_has_upload_filename_does_not_evaluate_field_truthiness(self):
        class FakeUpload:
            filename = "sample.png"

            def __bool__(self):
                raise TypeError("Cannot be converted to bool.")

        self.assertTrue(has_upload_filename(FakeUpload()))
        self.assertFalse(has_upload_filename(None))


if __name__ == "__main__":
    unittest.main()
