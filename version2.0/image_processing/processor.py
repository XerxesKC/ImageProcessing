from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from time import time
from typing import Callable

import numpy as np

from . import edges, enhancement, filters, grayscale, segmentation
from .descriptions import catalog, method_meta
from .utils import read_image, save_image


@dataclass(frozen=True)
class ProcessResult:
    result_path: Path
    method_name: str
    description: str
    output_mode: str
    params_used: dict


HANDLERS: dict[str, dict[str, Callable[[np.ndarray, dict], tuple[np.ndarray, str]]]] = {
    "grayscale": {"weighted": grayscale.weighted},
    "denoise": {
        "mean": filters.mean_filter,
        "median": filters.median_filter,
        "gaussian": filters.gaussian_filter,
        "bilateral": filters.bilateral_filter,
    },
    "enhancement": {
        "brightness": enhancement.brightness,
        "contrast": enhancement.contrast,
        "sharpen": enhancement.sharpen,
        "histogram": enhancement.histogram_equalization,
    },
    "edge": {
        "sobel": edges.sobel,
        "laplacian": edges.laplacian,
        "canny": edges.canny,
    },
    "segmentation": {
        "fixed": segmentation.fixed_threshold,
        "adaptive": segmentation.adaptive_threshold,
        "otsu": segmentation.otsu,
    },
}


def get_method_catalog() -> dict:
    return catalog()


def process_image(
    source_path: str | Path,
    result_dir: str | Path,
    category: str,
    method: str,
    params: dict | None = None,
) -> ProcessResult:
    params = params or {}
    source = Path(source_path)
    if not source.exists():
        raise ValueError("原始图像不存在，请重新上传。")

    try:
        handler = HANDLERS[category][method]
    except KeyError as exc:
        raise ValueError("未知的图像处理方法。") from exc

    image = read_image(source)
    processed, output_mode = handler(image, params)

    meta = method_meta(category, method)
    result_root = Path(result_dir)
    timestamp = int(time() * 1000)
    safe_stem = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in source.stem)
    filename = f"{safe_stem}_{method}_{timestamp}.png"
    result_path = result_root / filename
    save_image(result_path, processed)

    return ProcessResult(
        result_path=result_path,
        method_name=meta["name"],
        description=meta["description"],
        output_mode=output_mode,
        params_used=params,
    )

