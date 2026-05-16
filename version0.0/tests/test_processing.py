import unittest

import cv2
import numpy as np

from image_web.processing import (
    allowed_image_file,
    apply_operation,
    decode_image,
    encode_image,
)


class ProcessingTests(unittest.TestCase):
    def setUp(self):
        self.image = np.zeros((48, 64, 3), dtype=np.uint8)
        self.image[12:36, 18:46] = (40, 120, 220)

    def test_allowed_image_file_accepts_common_formats(self):
        self.assertTrue(allowed_image_file("sample.jpg"))
        self.assertTrue(allowed_image_file("scan.PNG"))
        self.assertTrue(allowed_image_file("result.webp"))
        self.assertFalse(allowed_image_file("notes.txt"))

    def test_decode_and_encode_round_trip_png_bytes(self):
        encoded = encode_image(self.image, ".png")
        decoded = decode_image(encoded)

        self.assertEqual(decoded.shape, self.image.shape)
        self.assertEqual(decoded.dtype, np.uint8)

    def test_each_operation_returns_displayable_color_image(self):
        for operation in ["denoise", "enhance", "edges", "segment"]:
            with self.subTest(operation=operation):
                result = apply_operation(self.image, operation)

                self.assertEqual(result.shape, self.image.shape)
                self.assertEqual(result.dtype, np.uint8)

    def test_edges_highlights_shape_boundary(self):
        result = apply_operation(self.image, "edges")
        gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)

        self.assertGreater(int(gray.sum()), 0)
        self.assertEqual(int(gray[24, 32]), 0)

    def test_unknown_operation_is_rejected(self):
        with self.assertRaises(ValueError):
            apply_operation(self.image, "unknown")


if __name__ == "__main__":
    unittest.main()
