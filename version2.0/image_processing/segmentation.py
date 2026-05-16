from __future__ import annotations

import cv2
import numpy as np

from .utils import clamp_int, ensure_gray, extract_by_mask, odd_kernel, overlay_mask


def _postprocess(mask: np.ndarray, params: dict) -> np.ndarray:
    operation = params.get("morphology", "none")
    if operation == "none":
        return mask
    ksize = odd_kernel(params.get("morph_ksize"), 3, 1, 21)
    iterations = clamp_int(params.get("iterations"), 1, 1, 8)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (ksize, ksize))
    operations = {
        "erode": lambda m: cv2.erode(m, kernel, iterations=iterations),
        "dilate": lambda m: cv2.dilate(m, kernel, iterations=iterations),
        "open": lambda m: cv2.morphologyEx(m, cv2.MORPH_OPEN, kernel, iterations=iterations),
        "close": lambda m: cv2.morphologyEx(m, cv2.MORPH_CLOSE, kernel, iterations=iterations),
    }
    return operations.get(operation, lambda m: m)(mask)


def _finish_mask(image: np.ndarray, mask: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    mask = _postprocess(mask, params)
    mode = params.get("output_mode", "color_overlay")
    if mode == "mask":
        return mask, "mask"
    if mode == "extract":
        return extract_by_mask(image, mask), "extract"
    return overlay_mask(image, mask), "color_overlay"


def fixed_threshold(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    gray = ensure_gray(image)
    threshold = clamp_int(params.get("threshold"), 127, 0, 255)
    max_value = clamp_int(params.get("max_value"), 255, 1, 255)
    threshold_type = cv2.THRESH_BINARY_INV if params.get("inverse") else cv2.THRESH_BINARY
    _, mask = cv2.threshold(gray, threshold, max_value, threshold_type)
    if max_value != 255:
        mask = cv2.convertScaleAbs(mask, alpha=255 / max_value)
    return _finish_mask(image, mask, params)


def adaptive_threshold(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    gray = ensure_gray(image)
    block_size = odd_kernel(params.get("block_size"), 11, 3, 99)
    c_value = clamp_int(params.get("c"), 2, -50, 50)
    method = cv2.ADAPTIVE_THRESH_GAUSSIAN_C if params.get("method") == "gaussian" else cv2.ADAPTIVE_THRESH_MEAN_C
    threshold_type = cv2.THRESH_BINARY_INV if params.get("inverse") else cv2.THRESH_BINARY
    mask = cv2.adaptiveThreshold(gray, 255, method, threshold_type, block_size, c_value)
    return _finish_mask(image, mask, params)


def otsu(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    gray = ensure_gray(image)
    if params.get("blur", True):
        gray = cv2.GaussianBlur(gray, (5, 5), 0)
    threshold_type = cv2.THRESH_BINARY_INV if params.get("inverse") else cv2.THRESH_BINARY
    _, mask = cv2.threshold(gray, 0, 255, threshold_type + cv2.THRESH_OTSU)
    return _finish_mask(image, mask, params)

