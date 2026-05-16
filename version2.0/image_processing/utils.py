from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np


def clamp_int(value: Any, default: int, minimum: int, maximum: int) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        number = default
    return max(minimum, min(maximum, number))


def clamp_float(value: Any, default: float, minimum: float, maximum: float) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        number = default
    return max(minimum, min(maximum, number))


def odd_kernel(value: Any, default: int = 3, minimum: int = 1, maximum: int = 31) -> int:
    kernel = clamp_int(value, default, minimum, maximum)
    if kernel % 2 == 0:
        kernel += 1
    return min(kernel, maximum if maximum % 2 == 1 else maximum - 1)


def read_image(path: str | Path) -> np.ndarray:
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("无法读取图像文件，请确认文件格式是否受支持。")
    return image


def ensure_gray(image: np.ndarray) -> np.ndarray:
    if len(image.shape) == 2:
        return image
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def save_image(path: str | Path, image: np.ndarray) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(target), image):
        raise ValueError("处理结果保存失败。")


def colorize_edges(base_bgr: np.ndarray, edges: np.ndarray, color=(0, 255, 255), alpha: float = 0.85) -> np.ndarray:
    overlay = base_bgr.copy()
    overlay[edges > 0] = color
    return cv2.addWeighted(overlay, alpha, base_bgr, 1 - alpha, 0)


def overlay_mask(base_bgr: np.ndarray, mask: np.ndarray, color=(255, 240, 0), alpha: float = 0.42) -> np.ndarray:
    overlay = base_bgr.copy()
    overlay[mask > 0] = color
    return cv2.addWeighted(overlay, alpha, base_bgr, 1 - alpha, 0)


def extract_by_mask(base_bgr: np.ndarray, mask: np.ndarray) -> np.ndarray:
    return cv2.bitwise_and(base_bgr, base_bgr, mask=mask)
