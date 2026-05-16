import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np

from image_processing.processor import get_method_catalog, process_image
from image_processing.enhancement import contrast


class ImageProcessingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.workdir = Path(self.tmp.name)
        self.source = self.workdir / "source.png"
        image = np.zeros((80, 100, 3), dtype=np.uint8)
        image[:, :50] = (30, 80, 160)
        image[:, 50:] = (220, 220, 220)
        cv2.rectangle(image, (20, 20), (70, 60), (255, 255, 255), -1)
        cv2.imwrite(str(self.source), image)

    def tearDown(self):
        self.tmp.cleanup()

    def test_catalog_exposes_required_categories(self):
        catalog = get_method_catalog()

        categories = {category["id"] for category in catalog["categories"]}
        self.assertIn("grayscale", categories)
        self.assertIn("denoise", categories)
        self.assertIn("enhancement", categories)
        self.assertIn("edge", categories)
        self.assertIn("segmentation", categories)

    def test_grayscale_saves_single_channel_visual_result(self):
        result = process_image(
            self.source,
            self.workdir,
            "grayscale",
            "weighted",
            {},
        )

        saved = cv2.imread(str(result.result_path), cv2.IMREAD_UNCHANGED)
        self.assertTrue(result.result_path.exists())
        self.assertEqual(saved.shape[:2], (80, 100))
        self.assertEqual(result.output_mode, "grayscale")
        self.assertIn("灰度", result.description)

    def test_canny_color_overlay_returns_color_image(self):
        result = process_image(
            self.source,
            self.workdir,
            "edge",
            "canny",
            {"threshold1": 40, "threshold2": 120, "output_mode": "color_overlay"},
        )

        saved = cv2.imread(str(result.result_path), cv2.IMREAD_COLOR)
        self.assertEqual(saved.shape, (80, 100, 3))
        self.assertEqual(result.output_mode, "color_overlay")
        self.assertIn("Canny", result.method_name)

    def test_otsu_mask_returns_binary_result(self):
        result = process_image(
            self.source,
            self.workdir,
            "segmentation",
            "otsu",
            {"output_mode": "mask", "blur": False},
        )

        saved = cv2.imread(str(result.result_path), cv2.IMREAD_GRAYSCALE)
        values = set(np.unique(saved).tolist())
        self.assertTrue(values.issubset({0, 255}))
        self.assertEqual(result.output_mode, "mask")

    def test_contrast_adjusts_around_mid_gray(self):
        image = np.array([[[64, 64, 64], [192, 192, 192]]], dtype=np.uint8)

        increased, _ = contrast(image, {"alpha": 2.0, "beta": 0})
        decreased, _ = contrast(image, {"alpha": 0.5, "beta": 0})

        self.assertEqual(increased[0, 0, 0], 0)
        self.assertEqual(increased[0, 1, 0], 255)
        self.assertEqual(decreased[0, 0, 0], 96)
        self.assertEqual(decreased[0, 1, 0], 160)


if __name__ == "__main__":
    unittest.main()
