import cv2
import numpy as np


METHOD_INFO = {
    "grayscale": {
        "label": "图像灰度化",
        "category": "基础处理",
        "description": "把 BGR 彩色图像按人眼亮度感知转换为单通道灰度，再以三通道形式显示。灰度化会去掉颜色信息，保留明暗结构，常作为阈值分割、边缘检测、形态学处理的前置步骤。",
    },
    "mean": {
        "label": "均值滤波",
        "category": "图像去噪",
        "description": "用核窗口内所有像素的平均值替换中心像素。核越大，随机噪声越容易被平滑，但边缘和细节也会更模糊，适合噪声较轻且对锐利边界要求不高的场景。",
    },
    "median": {
        "label": "中值滤波",
        "category": "图像去噪",
        "description": "用核窗口内像素的中位数替换中心像素。它对孤立的黑白椒盐噪声很有效，并且比均值滤波更能保留边缘轮廓。",
    },
    "gaussian": {
        "label": "高斯滤波",
        "category": "图像去噪",
        "description": "按高斯分布给邻域像素加权，距离中心越近权重越高。它比均值滤波更自然，常用于 Canny 等边缘检测前的预平滑。",
    },
    "bilateral": {
        "label": "双边滤波",
        "category": "图像去噪",
        "description": "同时考虑空间距离和像素颜色差异，只混合位置接近且颜色相近的像素。它比普通平滑更能保护边界，适合人像、物体轮廓等需要保边去噪的图像。",
    },
    "brightness": {
        "label": "亮度调整",
        "category": "图像增强",
        "description": "给每个像素加上同一个亮度偏移量。正值会整体变亮，负值会整体变暗，主要改变曝光感，不会主动扩大明暗差异。",
    },
    "contrast": {
        "label": "对比度增强",
        "category": "图像增强",
        "description": "以中灰 128 为中心拉伸或压缩像素：倍率大于 1 时亮部更亮、暗部更暗；倍率小于 1 时亮部和暗部都向中灰靠拢。它和亮度调整不同，不是简单曝光增益。",
    },
    "sharpen": {
        "label": "锐化增强",
        "category": "图像增强",
        "description": "用原图减去模糊图来强调局部变化。强度越高，纹理和边缘越清晰，但噪声和光晕也可能被放大。",
    },
    "hist_equalization": {
        "label": "亮度直方图均衡化",
        "category": "图像增强",
        "description": "只在 YCrCb 色彩空间中均衡 Y 亮度通道，尽量保留原来的色调和饱和度。适合整体偏灰、亮度层次不足的彩色图像。",
    },
    "clahe": {
        "label": "CLAHE 局部均衡化",
        "category": "图像增强",
        "description": "对局部小网格分别做限制对比度的直方图均衡化。它比全局均衡更能处理局部光照不均，并通过 Clip Limit 限制噪声被过度放大。",
    },
    "color_hist_equalization": {
        "label": "RGB 通道均衡化",
        "category": "图像增强",
        "description": "分别对 B、G、R 三个颜色通道做直方图均衡化。它能强化颜色通道差异，但可能改变原始色彩关系，适合作为实验性增强效果对比。",
    },
    "sobel": {
        "label": "Sobel 边缘检测",
        "category": "边缘检测",
        "description": "分别计算水平和垂直方向的一阶梯度，再合成为边缘强度图。它适合观察方向性边界，核越大响应越平滑但定位会略变宽。",
    },
    "laplacian": {
        "label": "Laplacian 边缘检测",
        "category": "边缘检测",
        "description": "计算二阶导数，对灰度快速变化区域产生响应。它能突出细线、纹理和孤立边缘，但对噪声较敏感，必要时可先做高斯滤波。",
    },
    "canny": {
        "label": "Canny 边缘检测",
        "category": "边缘检测",
        "description": "包含高斯平滑、梯度计算、非极大值抑制和双阈值连接。低阈值决定弱边缘保留范围，高阈值决定强边缘种子，通常能得到更干净连续的边缘。",
    },
    "threshold": {
        "label": "固定阈值分割",
        "category": "图像分割",
        "description": "把灰度值大于阈值的像素设为前景，小于等于阈值的像素设为背景。适合光照稳定、前景和背景灰度差异明显的图像。",
    },
    "adaptive_threshold": {
        "label": "自适应阈值分割",
        "category": "图像分割",
        "description": "为每个局部邻域单独计算阈值，再减去常数 C。邻域大小越大，越接近全局判断；C 会影响前景保留的宽松程度，适合光照不均场景。",
    },
    "otsu": {
        "label": "Otsu 阈值分割",
        "category": "图像分割",
        "description": "自动搜索能最大化前景和背景类间方差的阈值。它不需要手动阈值，适合灰度直方图呈现明显双峰分布的图像。",
    },
    "erode": {
        "label": "腐蚀",
        "category": "形态学处理",
        "description": "先阈值化得到二值图，再用结构元素收缩白色前景区域。腐蚀可去掉小白点、断开细连接，但会让目标边界向内缩小。",
    },
    "dilate": {
        "label": "膨胀",
        "category": "形态学处理",
        "description": "先阈值化得到二值图，再扩张白色前景区域。膨胀可填补小黑洞、连接近邻目标，但会让目标边界向外扩大。",
    },
    "morph_open": {
        "label": "开运算",
        "category": "形态学处理",
        "description": "先腐蚀再膨胀，常用于去除小的白色噪点，同时尽量保持较大目标的形状。",
    },
    "morph_close": {
        "label": "闭运算",
        "category": "形态学处理",
        "description": "先膨胀再腐蚀，常用于填补前景内部的小黑洞，并连接很近的断裂区域。",
    },
    "morph_gradient": {
        "label": "形态学梯度",
        "category": "形态学处理",
        "description": "用膨胀结果减去腐蚀结果，得到目标边界轮廓。它适合在二值分割后快速查看物体外边界。",
    },
    "morph_tophat": {
        "label": "顶帽运算",
        "category": "形态学处理",
        "description": "用原二值图减去开运算结果，突出比结构元素更小、更亮的细小目标或亮斑。",
    },
    "morph_blackhat": {
        "label": "黑帽运算",
        "category": "形态学处理",
        "description": "用闭运算结果减去原二值图，突出小的暗孔、裂缝或背景中的暗细节。",
    },
    "morph_open_close": {
        "label": "开闭联合后处理",
        "category": "形态学处理",
        "description": "先开运算去除小白噪点，再闭运算填补小黑洞。它是分割后常用的稳健清理流程，适合得到更连贯的前景区域。",
    },
}


MORPH_METHODS = {
    "erode": "erode",
    "dilate": "dilate",
    "morph_open": cv2.MORPH_OPEN,
    "morph_close": cv2.MORPH_CLOSE,
    "morph_gradient": cv2.MORPH_GRADIENT,
    "morph_tophat": cv2.MORPH_TOPHAT,
    "morph_blackhat": cv2.MORPH_BLACKHAT,
    "morph_open_close": "open_close",
    "morphology": "open_close",
}

EDGE_RENDER_COLOR = (0, 255, 255)
MASK_RENDER_COLOR = (255, 240, 0)


def _int_param(params, name, default, minimum=None, maximum=None):
    value = int(float(params.get(name, default)))
    if minimum is not None:
        value = max(minimum, value)
    if maximum is not None:
        value = min(maximum, value)
    return value


def _float_param(params, name, default, minimum=None, maximum=None):
    value = float(params.get(name, default))
    if minimum is not None:
        value = max(minimum, value)
    if maximum is not None:
        value = min(maximum, value)
    return value


def _odd_kernel(value, minimum=3, maximum=31):
    value = max(minimum, min(maximum, int(value)))
    if value % 2 == 0:
        value += 1
    return min(value, maximum if maximum % 2 == 1 else maximum - 1)


def _gray(image):
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def _bgr(gray_image):
    return cv2.cvtColor(gray_image, cv2.COLOR_GRAY2BGR)


def _centered_contrast(image, alpha):
    adjusted = (image.astype(np.float32) - 128.0) * alpha + 128.0
    return np.clip(adjusted, 0, 255).astype(np.uint8)


def _brightness(image, beta):
    adjusted = image.astype(np.float32) + beta
    return np.clip(adjusted, 0, 255).astype(np.uint8)


def _render_result(original, result, params, renderable=False, color=EDGE_RENDER_COLOR):
    mode = str(params.get("renderMode", "native"))
    if not renderable or mode == "native":
        return result

    gray = _gray(result)
    render_threshold = _int_param(params, "renderThreshold", 0, 0, 255)
    mask = gray > render_threshold
    colored = np.zeros_like(original)
    colored[mask] = color
    if mode == "color_map":
        return colored

    if mode == "overlay":
        alpha = _float_param(params, "overlayAlpha", 0.55, 0.05, 0.95)
        if not np.any(mask):
            return original.copy()
        blended = original.copy()
        overlay = cv2.addWeighted(original, 1.0 - alpha, colored, alpha, 0)
        blended[mask] = overlay[mask]
        return blended

    return result


def _binary_from_threshold(image, params):
    threshold = _int_param(params, "threshold", 127, 0, 255)
    _, binary = cv2.threshold(_gray(image), threshold, 255, cv2.THRESH_BINARY)
    return binary


def _morphology(image, method, params):
    binary = _binary_from_threshold(image, params)
    kernel_size = _odd_kernel(_int_param(params, "kernel", 3), 3, 31)
    iterations = _int_param(params, "iterations", 1, 1, 8)
    kernel = np.ones((kernel_size, kernel_size), dtype=np.uint8)
    operation = MORPH_METHODS[method]

    if operation == "erode":
        return cv2.erode(binary, kernel, iterations=iterations)
    if operation == "dilate":
        return cv2.dilate(binary, kernel, iterations=iterations)
    if operation == "open_close":
        opened = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=iterations)
        return cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel, iterations=iterations)
    return cv2.morphologyEx(binary, operation, kernel, iterations=iterations)


def process_image(image, method, params=None):
    """Apply one image processing method and return a BGR uint8 image."""
    if params is None:
        params = {}
    if image is None or not isinstance(image, np.ndarray):
        raise ValueError("image must be a NumPy array")
    if method == "morphology":
        method = "morph_open_close"
    if method not in METHOD_INFO:
        raise ValueError(f"unsupported method: {method}")

    if image.ndim == 2:
        image = _bgr(image)
    if image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("image must have one or three channels")
    image = image.astype(np.uint8, copy=False)
    original = image.copy()

    if method == "grayscale":
        result = _bgr(_gray(image))
        return _render_result(original, result, params, renderable=True)

    if method == "mean":
        kernel = _odd_kernel(_int_param(params, "kernel", 5))
        return cv2.blur(image, (kernel, kernel))

    if method == "median":
        kernel = _odd_kernel(_int_param(params, "kernel", 5))
        return cv2.medianBlur(image, kernel)

    if method == "gaussian":
        kernel = _odd_kernel(_int_param(params, "kernel", 5))
        sigma = _float_param(params, "sigma", 1.0, 0.0, 20.0)
        return cv2.GaussianBlur(image, (kernel, kernel), sigma)

    if method == "bilateral":
        diameter = _odd_kernel(_int_param(params, "diameter", 7), 3, 21)
        sigma_color = _float_param(params, "sigmaColor", 60, 1, 200)
        sigma_space = _float_param(params, "sigmaSpace", 60, 1, 200)
        return cv2.bilateralFilter(image, diameter, sigma_color, sigma_space)

    if method == "brightness":
        beta = _int_param(params, "beta", 30, -120, 120)
        return _brightness(image, beta)

    if method == "contrast":
        alpha = _float_param(params, "alpha", 1.25, 0.1, 3.0)
        return _centered_contrast(image, alpha)

    if method == "sharpen":
        amount = _float_param(params, "amount", 1.0, 0.0, 3.0)
        blurred = cv2.GaussianBlur(image, (0, 0), 1.0)
        return cv2.addWeighted(image, 1.0 + amount, blurred, -amount, 0)

    if method == "hist_equalization":
        ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)
        ycrcb[:, :, 0] = cv2.equalizeHist(ycrcb[:, :, 0])
        return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)

    if method == "clahe":
        clip_limit = _float_param(params, "clipLimit", 2.0, 0.5, 10.0)
        tile_grid = _int_param(params, "tileGrid", 8, 2, 16)
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_grid, tile_grid))
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

    if method == "color_hist_equalization":
        channels = cv2.split(image)
        equalized = [cv2.equalizeHist(channel) for channel in channels]
        return cv2.merge(equalized)

    if method == "sobel":
        kernel = _odd_kernel(_int_param(params, "kernel", 3), 3, 7)
        gray = _gray(image)
        grad_x = cv2.Sobel(gray, cv2.CV_16S, 1, 0, ksize=kernel)
        grad_y = cv2.Sobel(gray, cv2.CV_16S, 0, 1, ksize=kernel)
        abs_x = cv2.convertScaleAbs(grad_x)
        abs_y = cv2.convertScaleAbs(grad_y)
        result = _bgr(cv2.addWeighted(abs_x, 0.5, abs_y, 0.5, 0))
        return _render_result(original, result, params, renderable=True, color=EDGE_RENDER_COLOR)

    if method == "laplacian":
        kernel = _odd_kernel(_int_param(params, "kernel", 3), 1, 7)
        edge = cv2.Laplacian(_gray(image), cv2.CV_16S, ksize=kernel)
        result = _bgr(cv2.convertScaleAbs(edge))
        return _render_result(original, result, params, renderable=True, color=EDGE_RENDER_COLOR)

    if method == "canny":
        lower = _int_param(params, "lower", 80, 0, 255)
        upper = _int_param(params, "upper", 160, 0, 255)
        if upper < lower:
            lower, upper = upper, lower
        result = _bgr(cv2.Canny(_gray(image), lower, upper))
        return _render_result(original, result, params, renderable=True, color=EDGE_RENDER_COLOR)

    if method == "threshold":
        result = _bgr(_binary_from_threshold(image, params))
        return _render_result(original, result, params, renderable=True, color=MASK_RENDER_COLOR)

    if method == "adaptive_threshold":
        block_size = _odd_kernel(_int_param(params, "blockSize", 11), 3, 51)
        c_value = _int_param(params, "c", 2, -20, 20)
        binary = cv2.adaptiveThreshold(
            _gray(image),
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            block_size,
            c_value,
        )
        return _render_result(original, _bgr(binary), params, renderable=True, color=MASK_RENDER_COLOR)

    if method == "otsu":
        _, binary = cv2.threshold(_gray(image), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return _render_result(original, _bgr(binary), params, renderable=True, color=MASK_RENDER_COLOR)

    result = _bgr(_morphology(image, method, params))
    return _render_result(original, result, params, renderable=True, color=MASK_RENDER_COLOR)
