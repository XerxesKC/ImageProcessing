from __future__ import annotations

import os
from pathlib import Path
from uuid import uuid4

import cv2
from flask import Flask, jsonify, render_template, request, send_from_directory, url_for
from werkzeug.utils import secure_filename

from image_processing.processor import get_method_catalog, process_image


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
RESULT_DIR = BASE_DIR / "static" / "results"
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "bmp", "webp"}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _json_error(message: str, status: int = 400):
    return jsonify({"success": False, "error": message}), status


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/methods")
def methods():
    return jsonify(get_method_catalog())


@app.post("/api/upload")
def upload():
    uploaded = request.files.get("image")
    if uploaded is None or uploaded.filename == "":
        return _json_error("请选择要上传的图像文件。")
    if not _allowed_file(uploaded.filename):
        return _json_error("仅支持 jpg、jpeg、png、bmp、webp 格式。")

    original_name = secure_filename(uploaded.filename)
    suffix = Path(original_name).suffix.lower()
    filename = f"{Path(original_name).stem}_{uuid4().hex[:8]}{suffix}"
    target = UPLOAD_DIR / filename
    uploaded.save(target)

    image = cv2.imread(str(target), cv2.IMREAD_COLOR)
    if image is None:
        target.unlink(missing_ok=True)
        return _json_error("上传的文件无法作为图像读取。")

    height, width = image.shape[:2]
    return jsonify(
        {
            "success": True,
            "filename": filename,
            "original_name": uploaded.filename,
            "url": url_for("static", filename=f"uploads/{filename}"),
            "width": width,
            "height": height,
        }
    )


@app.post("/api/process")
def process():
    payload = request.get_json(silent=True) or {}
    filename = payload.get("filename")
    category = payload.get("category")
    method = payload.get("method")
    params = payload.get("params") or {}

    if not filename or not category or not method:
        return _json_error("缺少图像文件、处理类别或算法名称。")

    source = UPLOAD_DIR / Path(filename).name
    try:
        result = process_image(source, RESULT_DIR, category, method, params)
    except ValueError as exc:
        return _json_error(str(exc))
    except Exception as exc:
        return _json_error(f"图像处理失败：{exc}", 500)

    result_filename = result.result_path.name
    return jsonify(
        {
            "success": True,
            "result_url": url_for("static", filename=f"results/{result_filename}"),
            "download_url": url_for("download", filename=result_filename),
            "method_name": result.method_name,
            "description": result.description,
            "params_used": result.params_used,
            "output_mode": result.output_mode,
        }
    )


@app.get("/download/<path:filename>")
def download(filename: str):
    return send_from_directory(RESULT_DIR, Path(filename).name, as_attachment=True)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=False)
