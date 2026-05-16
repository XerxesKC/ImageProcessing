# 综合图像处理系统

这是一个用 Python 构建的网页版综合图像处理系统。系统支持图片上传、原图保存、图像处理、结果图保存，并在网页中同时展示原图和处理结果图。

项目不依赖 Flask、Django 等 Web 框架，而是使用 Python 标准库 `http.server` 提供网页服务；图像处理部分使用 OpenCV 和 NumPy 实现，适合课程设计、实验展示和二次扩展。

## 主要功能

- 上传图片：支持 `jpg`、`jpeg`、`png`、`bmp`、`tif`、`tiff`、`webp`。
- 保存图片：上传后的原图保存到 `data/uploads`，处理后的结果图保存到 `data/results`。
- 去噪：降低彩色图像中的随机噪声。
- 增强：提升局部对比度，并做轻量锐化。
- 边缘检测：提取图像中明显的轮廓边界。
- 图像分割：基于阈值和形态学操作生成前景区域，并叠加轮廓。
- 结果展示：网页中左右对比展示原图和结果图，并提供保存链接。

## 运行环境

当前项目主要依赖：

- Python 3.10
- OpenCV：图像读取、编码、去噪、边缘检测、形态学等。
- NumPy：矩阵运算和像素级处理。
- Python 标准库：HTTP 服务、文件上传解析、路径处理、单元测试。

不需要额外安装 Flask 或 pytest。

## 启动系统

在 PowerShell 中运行（示例路径）：

```powershell
cd version0.0
python app.py
```

也可以直接双击：

```text
run.bat
```

启动后浏览器访问终端输出的地址。默认优先使用：

```text
http://127.0.0.1:8000
```

如果 `8000` 端口已被占用，程序会自动尝试 `8001`、`8002` 等后续端口，并在终端输出实际访问地址。

## 使用方法

1. 打开网页。
2. 选择一张图片。
3. 在下拉框中选择处理功能：去噪、增强、边缘检测或分割。
4. 点击“开始处理”。
5. 页面会展示原图和结果图。
6. 点击图片下方链接即可保存原图或结果图。

## 项目结构

```text
version0.0
├── app.py
├── run.bat
├── README.md
├── image_web
│   ├── __init__.py
│   └── processing.py
├── static
│   └── style.css
├── tests
│   ├── test_processing.py
│   └── test_server.py
└── data
    ├── uploads
    └── results
```

说明：

- `app.py`：Web 服务入口，负责页面渲染、文件上传、结果返回和静态文件访问。
- `image_web/processing.py`：图像处理核心算法。
- `static/style.css`：网页样式。
- `tests`：自动化测试。
- `data/uploads`：运行时自动创建，用来保存上传原图。
- `data/results`：运行时自动创建，用来保存处理结果图。

## Web 服务技术细节

系统使用 `ThreadingHTTPServer` 启动本地 HTTP 服务，每个请求由 `ImageProcessingHandler` 处理。

核心请求流程：

1. `GET /`：返回主页面。
2. `POST /process`：接收上传图片和处理类型。
3. 服务端检查文件大小、文件扩展名和处理类型。
4. 使用 OpenCV 将上传的图片字节解码为 BGR 图像矩阵。
5. 根据用户选择调用对应图像处理函数。
6. 原图写入 `data/uploads`。
7. 结果图编码为 PNG 后写入 `data/results`。
8. 服务端重定向回首页，并带上原图和结果图的访问路径。
9. 首页同时展示原图和结果图。

上传大小限制为 16MB，由 `MAX_UPLOAD_SIZE` 控制。

## 图像处理算法细节

图像处理核心在 `image_web/processing.py` 中实现。OpenCV 默认使用 BGR 通道顺序，所以系统内部所有图像矩阵都按 BGR 处理。

### 1. 图片解码与编码

上传文件先被读取为二进制字节，然后通过：

```python
cv2.imdecode(buffer, cv2.IMREAD_COLOR)
```

转换为 `uint8` 类型的三通道 BGR 图像矩阵。

处理完成后，通过：

```python
cv2.imencode(".png", image)
```

把结果图编码为 PNG 字节并保存。

### 2. 去噪算法

去噪使用 OpenCV 的彩色非局部均值去噪：

```python
cv2.fastNlMeansDenoisingColored(image, None, 8, 8, 7, 21)
```

算法思想：

- 对每个像素，不只参考邻域内相邻像素，还会在更大的搜索窗口中寻找相似小块。
- 相似图像块会被赋予更高权重，用加权平均减少噪声。
- 相比普通均值滤波，高频细节和边缘更容易被保留。

参数含义：

- `h=8`：亮度通道去噪强度。
- `hColor=8`：颜色通道去噪强度。
- `templateWindowSize=7`：用于比较的小块窗口大小。
- `searchWindowSize=21`：搜索相似块的窗口大小。

适用场景：

- 手机照片噪点。
- 扫描图中的轻微颗粒。
- 弱光图片中的彩色噪声。

### 3. 图像增强算法

增强分为两步：局部对比度增强和轻量锐化。

第一步将 BGR 图像转换到 LAB 色彩空间：

```python
lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
```

LAB 中的 `L` 通道表示亮度，`A` 和 `B` 通道主要表示颜色信息。系统只对亮度通道做 CLAHE：

```python
clahe = cv2.createCLAHE(clipLimit=2.4, tileGridSize=(8, 8))
enhanced_l = clahe.apply(l_channel)
```

CLAHE 是“限制对比度的自适应直方图均衡化”。它会把图像分成多个小区域，分别进行直方图均衡化，同时通过 `clipLimit` 限制过度增强，避免噪声被明显放大。

第二步使用非锐化掩模思想进行轻量锐化：

```python
blurred = cv2.GaussianBlur(enhanced, (0, 0), 1.1)
cv2.addWeighted(enhanced, 1.18, blurred, -0.18, 0)
```

算法思想：

- 先得到一张高斯模糊图。
- 原图减去一部分模糊图，相当于强调细节和边缘。
- 增强后的图像会更清晰，局部对比度更强。

适用场景：

- 偏暗或对比度不足的图像。
- 纹理不明显的实验图、扫描图。
- 需要增强可视效果的展示图片。

### 4. 边缘检测算法

边缘检测使用 Canny 算法：

```python
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
gray = cv2.GaussianBlur(gray, (5, 5), 0)
edges = cv2.Canny(gray, 70, 160)
```

处理步骤：

1. 转为灰度图，减少颜色信息对边缘判断的干扰。
2. 使用高斯滤波降低噪声。
3. 使用 Canny 检测边缘。
4. 将单通道边缘图转回三通道，方便网页统一展示。

Canny 算法主要包括：

- 梯度计算：寻找灰度变化剧烈的位置。
- 非极大值抑制：让边缘变细。
- 双阈值检测：用高低阈值区分强边缘和弱边缘。
- 边缘连接：保留与强边缘连通的弱边缘。

当前阈值：

- 低阈值：`70`
- 高阈值：`160`

适用场景：

- 物体轮廓提取。
- 边界分析。
- 后续分割或形状检测的预处理。

### 5. 图像分割算法

当前分割功能使用 Otsu 阈值分割加形态学处理：

```python
_, mask = cv2.threshold(
    blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
)
```

Otsu 算法会自动寻找一个阈值，把图像分为前景和背景。它的目标是让前景和背景之间的类间方差最大，适合背景和目标灰度差异较明显的图片。

阈值分割后，系统使用形态学开运算和闭运算优化掩膜：

```python
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
```

形态学处理作用：

- 开运算：先腐蚀后膨胀，去除小噪点。
- 闭运算：先膨胀后腐蚀，填补前景区域中的小孔洞。

最后，系统将前景区域以绿色叠加到原图上，并用黄色轮廓线标出区域边界：

```python
overlay[mask > 0] = overlay[mask > 0] * 0.55 + green * 0.45
cv2.drawContours(overlay, contours, -1, (0, 255, 255), 2)
```

适用场景：

- 背景和目标亮度差异明显的图像。
- 简单物体区域提取。
- 课程实验中的基础分割演示。

## 输入输出说明

输入：

- 用户通过网页上传的图片文件。
- 用户选择的处理功能。

输出：

- 原图文件：保存在 `data/uploads`。
- 结果图文件：保存在 `data/results`。
- 网页展示：原图和结果图并排显示。

结果图统一保存为 PNG，避免多次处理时因 JPEG 压缩导致质量下降。

## 自动化测试

运行测试：

```powershell
cd version0.0
python -m unittest discover -s tests
```

测试覆盖内容：

- 常见图片扩展名校验。
- 图片编码和解码流程。
- 去噪、增强、边缘检测、分割四类处理函数。
- 边缘检测是否能提取出明显边界。
- 未知处理类型是否会被拒绝。
- 端口占用时是否能自动选择后续可用端口。
- 文件上传字段校验不会触发 `cgi.FieldStorage` 的布尔值异常。

## 常见问题

### 1. 启动后不是 8000 端口

如果本机已有服务占用 `8000`，程序会自动切换到后续端口。请以终端输出的地址为准。

### 2. 上传后提示格式不支持

请确认文件扩展名是以下类型之一：

```text
jpg, jpeg, png, bmp, tif, tiff, webp
```

### 3. 分割效果不理想

当前分割方法是传统阈值分割，适合目标和背景灰度差异比较明显的图像。如果图像背景复杂、光照不均或目标颜色接近背景，可以考虑后续扩展为 GrabCut、Watershed 或深度学习分割模型。

### 4. 去噪后图像变得偏软

非局部均值去噪会在降低噪声的同时平滑部分细节。可以在 `processing.py` 中适当降低 `h` 和 `hColor` 参数来保留更多细节。

## 可扩展方向

- 增加灰度化、二值化、旋转、裁剪、缩放等基础功能。
- 增加批量上传和批量处理。
- 增加参数调节界面，例如 Canny 阈值、CLAHE 强度、去噪强度。
- 增加处理历史记录。
- 增加基于 GrabCut 或 Watershed 的交互式分割。
- 增加深度学习模型，例如 U-Net、DeepLab 或 Segment Anything。
