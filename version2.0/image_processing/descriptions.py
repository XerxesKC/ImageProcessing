METHODS = {
    "grayscale": {
        "label": "灰度化",
        "methods": {
            "weighted": {
                "name": "加权灰度化",
                "description": "灰度化按照人眼对红、绿、蓝的敏感程度加权合成单通道图像，能够降低数据维度，并为边缘检测和阈值分割提供稳定输入。处理结果会保留亮度层次，但不再保留颜色信息。",
                "params": [],
            }
        },
    },
    "denoise": {
        "label": "图像去噪",
        "methods": {
            "mean": {
                "name": "均值滤波",
                "description": "均值滤波用邻域像素平均值替代当前像素，可以削弱随机噪声。核越大，平滑越强，但边缘和纹理也越容易被模糊。",
                "params": [{"id": "ksize", "label": "核大小", "type": "select", "default": 5, "options": [3, 5, 7, 9, 11]}],
            },
            "median": {
                "name": "中值滤波",
                "description": "中值滤波用邻域像素的中位数替代当前像素，特别适合去除椒盐噪声。相比均值滤波，它通常能更好地保护边缘。",
                "params": [{"id": "ksize", "label": "核大小", "type": "select", "default": 5, "options": [3, 5, 7, 9]}],
            },
            "gaussian": {
                "name": "高斯滤波",
                "description": "高斯滤波按照高斯分布进行加权平均，中心像素权重更高。它能自然地平滑随机噪声，也是 Canny 等算法常用的预处理步骤。",
                "params": [
                    {"id": "ksize", "label": "核大小", "type": "select", "default": 5, "options": [3, 5, 7, 9, 11]},
                    {"id": "sigma", "label": "Sigma", "type": "range", "default": 1.0, "min": 0, "max": 10, "step": 0.1},
                ],
            },
            "bilateral": {
                "name": "双边滤波",
                "description": "双边滤波同时考虑空间距离和颜色差异，能在降低噪声的同时尽量保留物体边界。它适合彩色图像和希望获得较好视觉观感的场景。",
                "params": [
                    {"id": "diameter", "label": "邻域直径", "type": "range", "default": 9, "min": 1, "max": 25, "step": 1},
                    {"id": "sigma_color", "label": "颜色 Sigma", "type": "range", "default": 75, "min": 1, "max": 200, "step": 1},
                    {"id": "sigma_space", "label": "空间 Sigma", "type": "range", "default": 75, "min": 1, "max": 200, "step": 1},
                ],
            },
        },
    },
    "enhancement": {
        "label": "图像增强",
        "methods": {
            "brightness": {
                "name": "亮度调整",
                "description": "亮度调整对所有像素增加或减少固定偏移值，用于修正过暗或过亮的图像。偏移过大可能产生过曝，偏移过小可能损失暗部细节。",
                "params": [{"id": "beta", "label": "亮度偏移", "type": "range", "default": 30, "min": -100, "max": 100, "step": 1}],
            },
            "contrast": {
                "name": "对比度增强",
                "description": "对比度增强通过线性放缩像素值扩大明暗差异，使主体和背景更容易区分。系数过高会导致亮部或暗部细节丢失。",
                "params": [
                    {"id": "alpha", "label": "对比度系数", "type": "range", "default": 1.5, "min": 0.5, "max": 3.0, "step": 0.1},
                    {"id": "beta", "label": "亮度偏移", "type": "range", "default": 0, "min": -80, "max": 80, "step": 1},
                ],
            },
            "sharpen": {
                "name": "锐化增强",
                "description": "锐化增强突出中心像素与周围像素的差异，从而增强边缘和纹理。它能让图像更清晰，但也可能放大噪声。",
                "params": [{"id": "strength", "label": "锐化强度", "type": "range", "default": 1.0, "min": 0, "max": 3, "step": 0.1}],
            },
            "histogram": {
                "name": "直方图均衡化",
                "description": "直方图均衡化重新分布亮度，使低对比度图像的暗部和亮部细节更容易观察。彩色模式下只处理亮度通道，尽量避免颜色失真。",
                "params": [{"id": "mode", "label": "处理模式", "type": "select", "default": "color_luminance", "options": [{"value": "color_luminance", "label": "彩色亮度通道"}, {"value": "gray", "label": "灰度均衡"}]}],
            },
        },
    },
    "edge": {
        "label": "边缘检测",
        "methods": {
            "sobel": {
                "name": "Sobel 边缘检测",
                "description": "Sobel 算子计算水平和垂直方向的一阶梯度，适合观察图像结构变化。它能稳定提取主要边缘，但对噪声较敏感。",
                "params": [
                    {"id": "direction", "label": "方向", "type": "select", "default": "xy", "options": [{"value": "xy", "label": "XY 综合"}, {"value": "x", "label": "X 方向"}, {"value": "y", "label": "Y 方向"}]},
                    {"id": "ksize", "label": "核大小", "type": "select", "default": 3, "options": [1, 3, 5, 7]},
                    {"id": "output_mode", "label": "结果显示", "type": "select", "default": "color_overlay", "options": [{"value": "color_overlay", "label": "彩色叠加"}, {"value": "edges", "label": "黑白边缘图"}]},
                ],
            },
            "laplacian": {
                "name": "Laplacian 边缘检测",
                "description": "Laplian 使用二阶导数突出灰度突变区域，可以检测多方向边缘。它能显示丰富纹理，但也容易放大噪声。",
                "params": [
                    {"id": "ksize", "label": "核大小", "type": "select", "default": 3, "options": [1, 3, 5, 7]},
                    {"id": "output_mode", "label": "结果显示", "type": "select", "default": "color_overlay", "options": [{"value": "color_overlay", "label": "彩色叠加"}, {"value": "edges", "label": "黑白边缘图"}]},
                ],
            },
            "canny": {
                "name": "Canny 边缘检测",
                "description": "Canny 通过平滑、梯度计算、非极大值抑制和双阈值连接提取连续边缘。低阈值越小，边缘越多；高阈值越大，保留的强边缘越少。",
                "params": [
                    {"id": "threshold1", "label": "低阈值", "type": "range", "default": 80, "min": 0, "max": 255, "step": 1},
                    {"id": "threshold2", "label": "高阈值", "type": "range", "default": 160, "min": 0, "max": 255, "step": 1},
                    {"id": "output_mode", "label": "结果显示", "type": "select", "default": "color_overlay", "options": [{"value": "color_overlay", "label": "彩色叠加"}, {"value": "edges", "label": "黑白边缘图"}]},
                ],
            },
        },
    },
    "segmentation": {
        "label": "图像分割",
        "methods": {
            "fixed": {
                "name": "固定阈值分割",
                "description": "固定阈值分割将灰度值高于或低于指定阈值的像素分成前景和背景，适合光照均匀、目标和背景亮度差明显的图像。",
                "params": [
                    {"id": "threshold", "label": "阈值", "type": "range", "default": 127, "min": 0, "max": 255, "step": 1},
                    {"id": "inverse", "label": "反向阈值", "type": "checkbox", "default": False},
                ],
            },
            "adaptive": {
                "name": "自适应阈值分割",
                "description": "自适应阈值根据局部邻域亮度计算阈值，比固定阈值更适合光照不均的图像。邻域过小会产生碎片，过大则接近全局阈值。",
                "params": [
                    {"id": "block_size", "label": "邻域大小", "type": "range", "default": 11, "min": 3, "max": 51, "step": 2},
                    {"id": "c", "label": "常数 C", "type": "range", "default": 2, "min": -20, "max": 20, "step": 1},
                    {"id": "method", "label": "局部方法", "type": "select", "default": "gaussian", "options": [{"value": "gaussian", "label": "高斯加权"}, {"value": "mean", "label": "均值"}]},
                ],
            },
            "otsu": {
                "name": "Otsu 阈值分割",
                "description": "Otsu 会自动寻找一个全局阈值，使前景和背景两类差异最大。它适合灰度直方图有明显双峰的图像，复杂背景下效果会受限。",
                "params": [{"id": "blur", "label": "高斯预处理", "type": "checkbox", "default": True}],
            },
        },
    },
}

SEGMENTATION_COMMON_PARAMS = [
    {"id": "output_mode", "label": "结果显示", "type": "select", "default": "color_overlay", "options": [{"value": "color_overlay", "label": "彩色遮罩"}, {"value": "mask", "label": "二值掩膜图"}, {"value": "extract", "label": "目标提取图"}]},
    {"id": "morphology", "label": "形态学后处理", "type": "select", "default": "none", "options": [{"value": "none", "label": "不处理"}, {"value": "erode", "label": "腐蚀"}, {"value": "dilate", "label": "膨胀"}, {"value": "open", "label": "开运算"}, {"value": "close", "label": "闭运算"}]},
    {"id": "morph_ksize", "label": "形态学核大小", "type": "select", "default": 3, "options": [3, 5, 7, 9]},
    {"id": "iterations", "label": "迭代次数", "type": "range", "default": 1, "min": 1, "max": 5, "step": 1},
]


def catalog() -> dict:
    categories = []
    for category_id, category in METHODS.items():
        methods = []
        for method_id, method in category["methods"].items():
            item = dict(method)
            item["id"] = method_id
            if category_id == "segmentation":
                item["params"] = [*item.get("params", []), *SEGMENTATION_COMMON_PARAMS]
            methods.append(item)
        categories.append({"id": category_id, "label": category["label"], "methods": methods})
    return {"categories": categories}


def method_meta(category: str, method: str) -> dict:
    try:
        return METHODS[category]["methods"][method]
    except KeyError as exc:
        raise ValueError("未知的图像处理方法。") from exc

