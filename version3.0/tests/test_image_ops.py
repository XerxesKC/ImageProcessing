import unittest

import cv2
import numpy as np

from app.image_ops import METHOD_INFO, process_image


def sample_color_image():
    image = np.zeros((32, 32, 3), dtype=np.uint8)
    image[:, :16] = (20, 80, 160)
    image[:, 16:] = (220, 180, 40)
    image[8:24, 8:24] = (250, 250, 250)
    return image


class ImageOpsTests(unittest.TestCase):
    def test_grayscale_returns_three_channel_equal_values(self):
        result = process_image(sample_color_image(), "grayscale", {})
        self.assertEqual(result.shape, (32, 32, 3))
        self.assertTrue(np.array_equal(result[:, :, 0], result[:, :, 1]))
        self.assertTrue(np.array_equal(result[:, :, 1], result[:, :, 2]))

    def test_mean_filter_preserves_shape_and_smooths_impulse(self):
        image = np.zeros((21, 21, 3), dtype=np.uint8)
        image[10, 10] = (255, 255, 255)
        result = process_image(image, "mean", {"kernel": 5})
        self.assertEqual(result.shape, image.shape)
        self.assertLess(int(result[10, 10, 0]), 255)
        self.assertGreater(int(result[10, 9, 0]), 0)

    def test_median_filter_removes_single_pixel_noise(self):
        image = np.zeros((21, 21, 3), dtype=np.uint8)
        image[10, 10] = (255, 255, 255)
        result = process_image(image, "median", {"kernel": 5})
        self.assertEqual(int(result[10, 10, 0]), 0)

    def test_brightness_adjustment_increases_pixel_values(self):
        image = np.full((12, 12, 3), 80, dtype=np.uint8)
        result = process_image(image, "brightness", {"beta": 40})
        self.assertEqual(int(result[0, 0, 0]), 120)

    def test_brightness_decrease_clips_at_zero_without_absolute_value(self):
        image = np.array([[[20, 80, 200]]], dtype=np.uint8)
        result = process_image(image, "brightness", {"beta": -80})
        self.assertEqual(result[0, 0].tolist(), [0, 0, 120])

    def test_contrast_increase_pushes_dark_and_bright_away_from_mid_gray(self):
        image = np.array([[[80, 128, 180]]], dtype=np.uint8)
        result = process_image(image, "contrast", {"alpha": 1.5})
        self.assertLess(int(result[0, 0, 0]), 80)
        self.assertEqual(int(result[0, 0, 1]), 128)
        self.assertGreater(int(result[0, 0, 2]), 180)

    def test_contrast_decrease_pulls_dark_and_bright_toward_mid_gray(self):
        image = np.array([[[80, 128, 180]]], dtype=np.uint8)
        result = process_image(image, "contrast", {"alpha": 0.5})
        self.assertGreater(int(result[0, 0, 0]), 80)
        self.assertEqual(int(result[0, 0, 1]), 128)
        self.assertLess(int(result[0, 0, 2]), 180)

    def test_color_map_render_mode_makes_binary_result_colored(self):
        image = sample_color_image()
        result = process_image(image, "threshold", {"threshold": 120, "renderMode": "color_map"})
        self.assertFalse(np.array_equal(result[:, :, 0], result[:, :, 1]))

    def test_overlay_render_mode_blends_binary_result_with_original_color(self):
        image = sample_color_image()
        result = process_image(image, "threshold", {"threshold": 120, "renderMode": "overlay", "overlayAlpha": 0.55})
        unique_values = set(np.unique(result).tolist())
        self.assertFalse(unique_values.issubset({0, 255}))
        self.assertEqual(result.shape, image.shape)

    def test_sobel_detects_vertical_boundary(self):
        image = sample_color_image()
        result = process_image(image, "sobel", {"kernel": 3})
        gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
        self.assertGreater(int(gray[:, 15:17].mean()), int(gray[:, :4].mean()))

    def test_fixed_threshold_segments_to_binary_values(self):
        image = sample_color_image()
        result = process_image(image, "threshold", {"threshold": 120})
        unique_values = set(np.unique(result).tolist())
        self.assertTrue(unique_values.issubset({0, 255}))

    def test_open_close_morphology_returns_binary_image(self):
        image = sample_color_image()
        result = process_image(image, "morph_open_close", {"threshold": 120, "kernel": 3, "iterations": 1})
        unique_values = set(np.unique(result).tolist())
        self.assertTrue(unique_values.issubset({0, 255}))

    def test_erosion_shrinks_binary_foreground(self):
        image = np.zeros((21, 21, 3), dtype=np.uint8)
        image[7:14, 7:14] = (255, 255, 255)
        result = process_image(image, "erode", {"threshold": 120, "kernel": 3, "iterations": 1})
        self.assertLess(int(cv2.cvtColor(result, cv2.COLOR_BGR2GRAY).sum()), int(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).sum()))

    def test_dilation_expands_binary_foreground(self):
        image = np.zeros((21, 21, 3), dtype=np.uint8)
        image[10, 10] = (255, 255, 255)
        result = process_image(image, "dilate", {"threshold": 120, "kernel": 3, "iterations": 1})
        self.assertGreater(int(cv2.cvtColor(result, cv2.COLOR_BGR2GRAY).sum()), int(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).sum()))

    def test_clahe_and_color_histogram_methods_preserve_color_shape(self):
        image = sample_color_image()
        self.assertEqual(process_image(image, "clahe", {"clipLimit": 2.0, "tileGrid": 8}).shape, image.shape)
        self.assertEqual(process_image(image, "color_hist_equalization", {}).shape, image.shape)

    def test_method_info_contains_descriptions_for_all_methods(self):
        for method in [
            "grayscale",
            "mean",
            "median",
            "gaussian",
            "bilateral",
            "brightness",
            "contrast",
            "sharpen",
            "hist_equalization",
            "clahe",
            "color_hist_equalization",
            "sobel",
            "laplacian",
            "canny",
            "threshold",
            "adaptive_threshold",
            "otsu",
            "erode",
            "dilate",
            "morph_open",
            "morph_close",
            "morph_gradient",
            "morph_tophat",
            "morph_blackhat",
            "morph_open_close",
        ]:
            self.assertIn(method, METHOD_INFO)
            self.assertTrue(METHOD_INFO[method]["description"])

    def test_unknown_method_raises_value_error(self):
        with self.assertRaises(ValueError):
            process_image(sample_color_image(), "missing", {})


if __name__ == "__main__":
    unittest.main()
