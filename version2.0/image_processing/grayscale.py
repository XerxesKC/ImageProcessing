from __future__ import annotations

import cv2
import numpy as np


def weighted(image: np.ndarray, params: dict) -> tuple[np.ndarray, str]:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return gray, "grayscale"

