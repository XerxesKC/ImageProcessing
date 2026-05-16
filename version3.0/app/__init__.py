"""Image processing web application package."""

import base64
import json

import cv2
import numpy as np
from flask import Flask, jsonify, render_template, request

from .image_ops import METHOD_INFO, process_image


def create_app(config=None):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.update(MAX_CONTENT_LENGTH=16 * 1024 * 1024)
    if config:
        app.config.update(config)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/methods")
    def methods():
        return jsonify({"methods": METHOD_INFO})

    @app.post("/process")
    def process():
        if "image" not in request.files:
            return jsonify({"error": "请先上传一张图像。"}), 400

        file = request.files["image"]
        method = request.form.get("method", "grayscale")
        try:
            params = json.loads(request.form.get("params", "{}"))
        except json.JSONDecodeError:
            return jsonify({"error": "参数格式无效。"}), 400

        data = np.frombuffer(file.read(), dtype=np.uint8)
        image = cv2.imdecode(data, cv2.IMREAD_COLOR)
        if image is None:
            return jsonify({"error": "无法读取该图像，请换用 PNG、JPG 或 BMP 文件。"}), 400

        try:
            result = process_image(image, method, params)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        ok, buffer = cv2.imencode(".png", result)
        if not ok:
            return jsonify({"error": "处理结果编码失败。"}), 500

        encoded = base64.b64encode(buffer.tobytes()).decode("ascii")
        info = METHOD_INFO[method]
        return jsonify(
            {
                "image": f"data:image/png;base64,{encoded}",
                "method": method,
                "label": info["label"],
                "category": info["category"],
                "description": info["description"],
            }
        )

    return app
