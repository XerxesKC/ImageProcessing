from __future__ import annotations

import cv2
import numpy as np

from .utils import clamp_float, clamp_int, ensure_gray


def brightness(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    beta = clamp_int(params.get("beta"), 30, -150, 150)
    return cv2.convertScaleAbs(image, alpha=1.0, beta=beta), "color"


def contrast(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    alpha = clamp_float(params.get("alpha"), 1.5, 0.1, 4.0)
    beta = clamp_int(params.get("beta"), 0, -100, 100)
    adjusted = (image.astype(np.float32) - 128.0) * alpha + 128.0 + beta
    return np.clip(adjusted, 0, 255).astype(np.uint8), "color"


def sharpen(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    strength = clamp_float(params.get("strength"), 1.0, 0.0, 3.0)
    blurred = cv2.GaussianBlur(image, (0, 0), 2.0)
    result = cv2.addWeighted(image, 1.0 + strength, blurred, -strength, 0)
    return np.clip(result, 0, 255).astype(np.uint8), "color"


def histogram_equalization(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    mode = params.get("mode", "color_luminance")
    if mode == "gray":
        gray = ensure_gray(image)
        return cv2.equalizeHist(gray), "grayscale"

    ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)
    ycrcb[:, :, 0] = cv2.equalizeHist(ycrcb[:, :, 0])
    return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR), "color"
