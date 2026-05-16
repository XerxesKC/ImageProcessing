from __future__ import annotations

import cv2
import numpy as np

from .utils import clamp_int, colorize_edges, ensure_gray, odd_kernel


def _finish_edges(image: np.ndarray, edges: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    mode = params.get("output_mode", "color_overlay")
    if mode == "edges":
        return edges, "edges"
    return colorize_edges(image, edges), "color_overlay"


def sobel(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    gray = ensure_gray(image)
    ksize = odd_kernel(params.get("ksize"), 3, 1, 7)
    direction = params.get("direction", "xy")

    if direction == "x":
        grad = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=ksize)
    elif direction == "y":
        grad = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=ksize)
    else:
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=ksize)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=ksize)
        grad = cv2.magnitude(grad_x, grad_y)

    edges = cv2.convertScaleAbs(grad)
    _, edges = cv2.threshold(edges, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return _finish_edges(image, edges, params)


def laplacian(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    gray = ensure_gray(image)
    ksize = odd_kernel(params.get("ksize"), 3, 1, 7)
    lap = cv2.Laplacian(gray, cv2.CV_64F, ksize=ksize)
    edges = cv2.convertScaleAbs(lap)
    _, edges = cv2.threshold(edges, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return _finish_edges(image, edges, params)


def canny(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    gray = ensure_gray(image)
    threshold1 = clamp_int(params.get("threshold1"), 80, 0, 255)
    threshold2 = clamp_int(params.get("threshold2"), 160, 0, 255)
    if threshold1 > threshold2:
        threshold1, threshold2 = threshold2, threshold1
    blur = cv2.GaussianBlur(gray, (5, 5), 1.0)
    edges = cv2.Canny(blur, threshold1, threshold2)
    return _finish_edges(image, edges, params)

