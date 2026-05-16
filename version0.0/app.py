from __future__ import annotations

import cgi
import html
import mimetypes
import os
import socket
import uuid
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

from image_web.processing import (
    allowed_image_file,
    apply_operation,
    decode_image,
    encode_image,
)


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
RESULT_DIR = BASE_DIR / "data" / "results"
STATIC_DIR = BASE_DIR / "static"
MAX_UPLOAD_SIZE = 16 * 1024 * 1024

OPERATIONS = {
    "denoise": "去噪",
    "enhance": "增强",
    "edges": "边缘检测",
    "segment": "分割",
}


def ensure_directories() -> None:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    RESULT_DIR.mkdir(parents=True, exist_ok=True)


def find_available_port(host: str, start_port: int, attempts: int = 20) -> int:
    for offset in range(attempts):
        port = start_port + offset
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                probe.bind((host, port))
            except OSError:
                continue
        return port
    raise OSError(f"未找到可用端口: {start_port}-{start_port + attempts - 1}")


def has_upload_filename(file_item: object) -> bool:
    return file_item is not None and bool(getattr(file_item, "filename", ""))


def render_page(message: str = "", original: str = "", result: str = "", operation: str = "denoise") -> bytes:
    options = "\n".join(
        f'<option value="{key}" {"selected" if key == operation else ""}>{label}</option>'
        for key, label in OPERATIONS.items()
    )
    message_html = f'<div class="notice">{html.escape(message)}</div>' if message else ""
    gallery = ""
    if original and result:
        gallery = f"""
        <section class="comparison" aria-label="处理结果对比">
          <article>
            <header>原图</header>
            <img src="{html.escape(original)}" alt="上传的原始图片">
            <a href="{html.escape(original)}" download>保存原图</a>
          </article>
          <article>
            <header>结果图</header>
            <img src="{html.escape(result)}" alt="处理后的结果图片">
            <a class="primary-link" href="{html.escape(result)}" download>保存结果图</a>
          </article>
        </section>
        """
    page = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>综合图像处理系统</title>
  <link rel="stylesheet" href="/static/style.css">
</head>
<body>
  <main>
    <section class="workspace">
      <div class="title-block">
        <p>Image Processing Lab</p>
        <h1>综合图像处理系统</h1>
      </div>
      <form method="post" action="/process" enctype="multipart/form-data">
        <label class="file-field">
          <span>上传图片</span>
          <input type="file" name="image" accept="image/*" required>
        </label>
        <label>
          <span>处理功能</span>
          <select name="operation">{options}</select>
        </label>
        <button type="submit">开始处理</button>
      </form>
      {message_html}
    </section>
    {gallery}
  </main>
</body>
</html>"""
    return page.encode("utf-8")


class ImageProcessingHandler(BaseHTTPRequestHandler):
    server_version = "ImageProcessingHTTP/0.1"

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            query = parse_qs(parsed.query)
            self.send_html(
                render_page(
                    message=query.get("message", [""])[0],
                    original=query.get("original", [""])[0],
                    result=query.get("result", [""])[0],
                    operation=query.get("operation", ["denoise"])[0],
                )
            )
            return
        if parsed.path.startswith("/static/"):
            self.serve_file(STATIC_DIR, parsed.path.removeprefix("/static/"))
            return
        if parsed.path.startswith("/media/uploads/"):
            self.serve_file(UPLOAD_DIR, parsed.path.removeprefix("/media/uploads/"), attachment=True)
            return
        if parsed.path.startswith("/media/results/"):
            self.serve_file(RESULT_DIR, parsed.path.removeprefix("/media/results/"), attachment=True)
            return
        self.send_error(HTTPStatus.NOT_FOUND, "页面不存在")

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/process":
            self.send_error(HTTPStatus.NOT_FOUND, "页面不存在")
            return
        try:
            original_url, result_url, operation = self.process_upload()
        except ValueError as exc:
            self.redirect(f"/?message={quote(str(exc))}")
            return
        self.redirect(
            f"/?message={quote('处理完成，可以查看并保存图片。')}"
            f"&original={quote(original_url)}&result={quote(result_url)}&operation={quote(operation)}"
        )

    def process_upload(self) -> tuple[str, str, str]:
        content_length = int(self.headers.get("Content-Length", "0"))
        if content_length <= 0 or content_length > MAX_UPLOAD_SIZE:
            raise ValueError("请选择不超过 16MB 的图片。")

        form = cgi.FieldStorage(
            fp=self.rfile,
            headers=self.headers,
            environ={
                "REQUEST_METHOD": "POST",
                "CONTENT_TYPE": self.headers.get("Content-Type", ""),
                "CONTENT_LENGTH": str(content_length),
            },
        )
        file_item = form["image"] if "image" in form else None
        operation = form.getfirst("operation", "denoise")
        if operation not in OPERATIONS:
            raise ValueError("请选择有效的处理功能。")
        if not has_upload_filename(file_item):
            raise ValueError("请上传一张图片。")
        if not allowed_image_file(file_item.filename):
            raise ValueError("仅支持 jpg、png、bmp、tif、webp 等图片格式。")

        raw = file_item.file.read()
        image = decode_image(raw)
        image_id = uuid.uuid4().hex
        suffix = Path(file_item.filename).suffix.lower() or ".png"
        original_name = f"{image_id}{suffix}"
        result_name = f"{image_id}_{operation}.png"
        (UPLOAD_DIR / original_name).write_bytes(raw)
        result = apply_operation(image, operation)
        (RESULT_DIR / result_name).write_bytes(encode_image(result, ".png"))
        return (
            f"/media/uploads/{original_name}",
            f"/media/results/{result_name}",
            operation,
        )

    def serve_file(self, root: Path, relative_name: str, attachment: bool = False) -> None:
        safe_name = Path(relative_name).name
        file_path = (root / safe_name).resolve()
        if root.resolve() not in file_path.parents or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "文件不存在")
            return
        content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(file_path.stat().st_size))
        if attachment:
            self.send_header("Content-Disposition", f'inline; filename="{file_path.name}"')
        self.end_headers()
        with file_path.open("rb") as handle:
            self.wfile.write(handle.read())

    def redirect(self, location: str) -> None:
        self.send_response(HTTPStatus.SEE_OTHER)
        self.send_header("Location", location)
        self.end_headers()

    def send_html(self, content: bytes) -> None:
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format: str, *args: object) -> None:
        print(f"{self.address_string()} - {format % args}")


def main() -> None:
    ensure_directories()
    host = os.environ.get("IMAGE_WEB_HOST", "127.0.0.1")
    requested_port = int(os.environ.get("IMAGE_WEB_PORT", "8000"))
    port = find_available_port(host, requested_port)
    server = ThreadingHTTPServer((host, port), ImageProcessingHandler)
    if port != requested_port:
        print(f"端口 {requested_port} 已占用，自动改用 {port}。")
    print(f"综合图像处理系统已启动: http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
