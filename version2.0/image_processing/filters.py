from __future__ import annotations

import cv2
import numpy as np

from .utils import clamp_float, clamp_int, odd_kernel


def mean_filter(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    ksize = odd_kernel(params.get("ksize"), 5, 3, 31)
    return cv2.blur(image, (ksize, ksize)), "color"


def median_filter(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    ksize = odd_kernel(params.get("ksize"), 5, 3, 31)
    return cv2.medianBlur(image, ksize), "color"


def gaussian_filter(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    ksize = odd_kernel(params.get("ksize"), 5, 3, 31)
    sigma = clamp_float(params.get("sigma"), 1.0, 0.0, 20.0)
    return cv2.GaussianBlur(image, (ksize, ksize), sigma), "color"


def bilateral_filter(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    diameter = clamp_int(params.get("diameter"), 9, 1, 25)
    sigma_color = clamp_float(params.get("sigma_color"), 75, 1, 250)
    sigma_space = clamp_float(params.get("sigma_space"), 75, 1, 250)
    return cv2.bilateralFilter(image, diameter, sigma_color, sigma_space), "color"

