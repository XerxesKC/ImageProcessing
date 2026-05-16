# 综合图像处理系统

本项目是一个基于 Flask、OpenCV 和 NumPy 的本地图像处理网页系统。用户可以在浏览器中上传一张图像，选择处理方法，调节参数，同屏查看原始图像和处理结果，并下载处理后的 PNG 图像。

## 快速运行

双击项目根目录下的：

```text
run_server.bat
```

脚本会自动执行以下工作：

1. 切换到当前项目目录。
2. 检查系统 `PATH` 中是否可以直接调用 `python`。
3. 启动 Flask 服务。
4. 自动打开 `http://127.0.0.1:5000`。

使用系统时请保持 bat 打开的命令行窗口不要关闭。需要停止服务时，在该窗口按 `Ctrl+C`，或者直接关闭窗口。

也可以手动运行（示例路径）：

```powershell
cd version3.0
python app.py
```

浏览器打开：

```text
http://127.0.0.1:5000
```

## 环境依赖

项目使用的 Conda Python 环境：

- Python 3.10
- Flask 3.1.3
- opencv-python 4.13.0.92
- NumPy 2.2.6

`requirements.txt` 中记录了运行依赖。测试使用 Python 标准库 `unittest`，没有额外安装 `pytest`。

## 项目结构

```text
version3.0
├── app.py
├── run_server.bat
├── requirements.txt
├── README.md
├── app
│   ├── __init__.py
│   └── image_ops.py
├── static
│   ├── css
│   │   └── styles.css
│   └── js
│       └── main.js
├── templates
│   └── index.html
├── tests
│   ├── test_app.py
│   └── test_image_ops.py
└── docs
    └── superpowers
        ├── specs
        │   └── 2026-05-13-image-processing-system-design.md
        └── plans
            └── 2026-05-13-image-processing-system.md
```

核心职责：

- `app.py`：Flask 启动入口。
- `app/__init__.py`：创建 Flask 应用，提供 `/`、`/methods`、`/process` 三个路由。
- `app/image_ops.py`：所有图像处理算法和方法说明元数据。
- `templates/index.html`：主页面结构。
- `static/js/main.js`：上传、参数渲染、请求处理、结果显示和下载逻辑。
- `static/css/styles.css`：界面视觉样式。
- `tests/`：算法和 Flask API 的回归测试。
- `docs/superpowers/`：使用 Superpowers 过程中产生的设计文档和实现计划。

## Web API 设计

### `GET /`

返回主页面。

### `GET /methods`

返回所有处理方法的元数据，包括：

- 方法 key
- 中文名称
- 分类
- 方法说明

前端通过该接口动态生成处理方法下拉列表。

### `POST /process`

表单字段：

- `image`：上传的图像文件。
- `method`：处理方法 key。
- `params`：JSON 字符串，包含该方法需要的参数。

返回 JSON：

```json
{
  "image": "data:image/png;base64,...",
  "method": "contrast",
  "label": "对比度增强",
  "category": "图像增强",
  "description": "..."
}
```

后端会用 OpenCV 解码上传图像，调用 `process_image()`，再把结果编码为 PNG Data URL 返回前端。

## 图像处理算法说明

### 灰度化

使用 OpenCV 的 BGR 到 Gray 转换。灰度化会移除颜色信息，只保留亮度结构。为了方便统一显示和后续 PNG 编码，灰度结果会再转回三通道 BGR。

### 去噪

均值滤波：

- 使用 `cv2.blur(image, (kernel, kernel))`。
- 用邻域平均值替换中心像素。
- 核越大，平滑越强，但边缘越模糊。

中值滤波：

- 使用 `cv2.medianBlur(image, kernel)`。
- 用邻域中位数替换中心像素。
- 对椒盐噪声尤其有效。

高斯滤波：

- 使用 `cv2.GaussianBlur(image, (kernel, kernel), sigma)`。
- 按高斯权重平滑图像。
- 常用于边缘检测前的预处理。

双边滤波：

- 使用 `cv2.bilateralFilter(image, diameter, sigmaColor, sigmaSpace)`。
- 同时考虑空间距离和颜色差异。
- 能在降低噪声时保留边界。

### 图像增强

亮度调整：

- 公式：`output = clip(input + beta, 0, 255)`。
- 正 `beta` 变亮，负 `beta` 变暗。
- 重要修复：早期版本使用了 `cv2.convertScaleAbs`，它会对负值取绝对值，导致亮度拉低时出现类似反色的异常效果。现在已改为普通加法加裁剪。

对比度增强：

- 公式：`output = clip((input - 128) * alpha + 128, 0, 255)`。
- `alpha > 1` 时，亮部更亮，暗部更暗。
- `alpha < 1` 时，亮部和暗部都向中灰 128 靠拢。
- 重要修复：早期版本使用 `input * alpha`，这更像曝光增益，会把整体推亮。现在已改为以中灰为中心的对比度调整。

锐化增强：

- 先做高斯模糊，再用原图减去模糊图形成反遮罩锐化。
- 实现：`cv2.addWeighted(image, 1 + amount, blurred, -amount, 0)`。
- 强度越高，边缘越清晰，但噪声也可能被放大。

亮度直方图均衡化：

- 在 YCrCb 色彩空间中只均衡 Y 亮度通道。
- 尽量保留原始色调和饱和度。
- 适合整体亮度层次不足的彩色图像。

CLAHE 局部均衡化：

- 使用 `cv2.createCLAHE()`。
- 在 LAB 色彩空间中增强 L 明度通道。
- 对局部光照不均更稳健，`clipLimit` 可限制噪声放大。

RGB 通道均衡化：

- 分别对 B、G、R 三个通道做 `cv2.equalizeHist()`。
- 能强化颜色通道差异，但可能改变原图色彩关系。
- 适合作为实验性效果对比。

### 边缘检测

Sobel：

- 分别计算 X/Y 方向一阶梯度。
- 使用 `cv2.Sobel()` 和 `cv2.addWeighted()` 合成边缘强度。
- 适合观察方向性边缘。

Laplacian：

- 使用二阶导数检测灰度快速变化区域。
- 对细线和纹理敏感，也更容易受噪声影响。

Canny：

- 使用 `cv2.Canny(gray, lower, upper)`。
- 包含平滑、梯度、非极大值抑制和双阈值连接。
- 低阈值影响弱边缘保留，高阈值影响强边缘种子。

### 图像分割

固定阈值：

- 使用 `cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)`。
- 适合光照均匀、前景背景灰度差明显的图像。

自适应阈值：

- 使用 `cv2.adaptiveThreshold()`。
- 每个局部邻域单独计算阈值。
- 适合光照不均匀的图像。

Otsu 阈值：

- 使用 `cv2.THRESH_OTSU` 自动寻找阈值。
- 适合直方图有较明显双峰分布的图像。

### 形态学处理

所有形态学方法都会先用阈值生成二值图，再进行结构元素操作。

腐蚀：

- 使用 `cv2.erode()`。
- 收缩白色前景，去除小白点，断开细连接。

膨胀：

- 使用 `cv2.dilate()`。
- 扩张白色前景，填补小孔，连接近邻目标。

开运算：

- 先腐蚀再膨胀。
- 用于去除小白噪点。

闭运算：

- 先膨胀再腐蚀。
- 用于填补前景内部小黑洞。

形态学梯度：

- 膨胀结果减去腐蚀结果。
- 用于提取目标轮廓。

顶帽：

- 原图减去开运算结果。
- 用于突出小的亮目标。

黑帽：

- 闭运算结果减去原图。
- 用于突出小的暗孔或暗裂缝。

开闭联合后处理：

- 先开运算去噪，再闭运算填洞。
- 适合作为阈值分割后的通用清理流程。

### 结果呈现方式

对灰度、边缘、分割和形态学这类黑白结果，系统提供三种显示方式：

- 原始灰度/二值：忠实显示算法输出。
- 伪彩色增强：用 OpenCV 色彩映射把强度图转成彩色图，更便于观察细节。
- 彩色叠加原图：把结果叠加在原图上，便于理解边缘或分割区域对应的真实图像位置。

## UI 设计方案

前端使用 HTML、Tailwind CDN、Lucide 图标和少量自定义 CSS。没有使用复杂前端框架，目的是降低运行和部署成本。

设计目标：

- 第一屏就是可用工作台，不做营销式落地页。
- 左侧集中放上传、方法选择、参数和下载操作。
- 右侧同屏显示原图与处理结果。
- 方法说明紧跟参数面板，用户调整时能立即看到该方法的作用和适用场景。
- 深色专业实验台风格，适合图像对比查看。
- 控件使用稳定尺寸，避免参数变化造成布局跳动。
- 按钮和可交互元素有 hover、focus-visible 状态。
- 遵守 `prefers-reduced-motion`，减少不必要动画。

使用 `ui-ux-pro-max` 技能时，检索到的设计方向是数据密集型专业工作台，主色建议为深色背景、浅色正文和绿色强调色。实现时采用：

- 背景：深 slate 色系。
- 强调色：emerald/green。
- 卡片：低圆角、细边框、低透明度深色面板。
- 图标：Lucide，避免使用 emoji 图标。
- 预览区：固定舞台容器，图像 `object-fit: contain`，防止溢出。

## Superpowers 插件调用过程和中间产物

整个任务按要求调用了 `Superpowers` 插件相关能力，主要使用过程如下：

1. `Superpowers:using-superpowers`
   - 用于确认本轮任务需要遵循技能工作流。

2. `Superpowers:brainstorming`
   - 在实现前先形成简化设计。
   - 产物：`docs/superpowers/specs/2026-05-13-image-processing-system-design.md`。
   - 说明：技能原本要求更严格的逐步确认。由于用户明确要求直接构建完整项目，流程被压缩为简短设计确认后执行。

3. `Superpowers:writing-plans`
   - 用于把设计转成实现计划。
   - 产物：`docs/superpowers/plans/2026-05-13-image-processing-system.md`。

4. `Superpowers:test-driven-development`
   - 用于核心算法和 Flask API 的测试优先开发。
   - 先写失败测试，再实现功能，再验证通过。
   - 代表性测试包括：灰度化、滤波、亮度、对比度、边缘检测、阈值分割、形态学处理、彩色显示模式、Flask `/process` 接口。

5. `Superpowers:receiving-code-review`
   - 用于处理用户反馈，不直接盲改，而是先确认反馈对应的技术问题。
   - 例如对比度、亮度、形态学、直方图均衡化这些反馈都先定位现有实现，再添加测试和修复。

6. `Superpowers:systematic-debugging`
   - 用于定位亮度拉低异常的根因。
   - 根因是 `cv2.convertScaleAbs` 会取绝对值，不适合作为亮度负偏移算法。

7. `Superpowers:verification-before-completion`
   - 每次声称完成前都重新运行测试、编译检查或 HTTP 接口验证。

中间产物已经放入项目目录：

- `docs/superpowers/specs/2026-05-13-image-processing-system-design.md`
- `docs/superpowers/plans/2026-05-13-image-processing-system.md`

## 迭代过程记录

### 第一版实现

用户要求构建一个完整可运行的综合图像处理系统，并指定：

- 项目目录为 `version3.0`。
- 使用当前可用的 Python 环境。
- 前端设计调用 `ui-ux-pro-max`。
- 全流程调用 `Superpowers` 插件。

第一版完成内容：

- Flask Web 应用。
- 上传图像。
- 多种图像处理算法。
- 参数调节。
- 原图和结果同屏显示。
- 方法说明。
- 下载处理结果。
- 单元测试和启动说明。

第一版验证：

- `unittest` 初始为 13 个测试通过。
- Flask 首页和 `/methods` 接口返回 HTTP 200。

### 用户指出的问题和修复

#### 1. 对比度算法不对

用户指出：拉高对比度时应该亮的更亮、暗的更暗；拉低时反之。但当时效果看起来像曝光调整。

问题原因：

- 初始实现使用 `cv2.convertScaleAbs(image, alpha=alpha, beta=0)`。
- 这相当于围绕 0 做乘法，像素整体被放大，暗部也可能变亮。
- 它更接近曝光或增益，不是标准的中灰中心对比度调整。

修复：

- 改为以中灰 128 为中心：

```python
output = clip((input - 128) * alpha + 128, 0, 255)
```

新增测试：

- `test_contrast_increase_pushes_dark_and_bright_away_from_mid_gray`
- `test_contrast_decrease_pulls_dark_and_bright_toward_mid_gray`

#### 2. 黑白结果图不够直观

用户指出：彩图可能比单纯黑白处理结果效果更好，或者让用户手动选择处理效果。

修复：

- 增加结果呈现参数 `renderMode`：
  - `native`：原始灰度/二值。
  - `color_map`：伪彩色增强。
  - `overlay`：彩色叠加原图。
- 增加叠加强度参数 `overlayAlpha`。
- 前端参数面板支持 `select` 类型控件。

新增测试：

- `test_color_map_render_mode_makes_binary_result_colored`
- `test_overlay_render_mode_blends_binary_result_with_original_color`

#### 3. 形态学后处理只有一种

用户指出：形态学后处理应包括腐蚀、膨胀等，但页面只有一种。

问题原因：

- 初始版本只提供了一个“形态学后处理”，内部做开运算和闭运算。
- 没有把腐蚀、膨胀、开运算、闭运算等作为独立方法暴露给用户。

修复：

- 新增独立方法：
  - 腐蚀 `erode`
  - 膨胀 `dilate`
  - 开运算 `morph_open`
  - 闭运算 `morph_close`
  - 形态学梯度 `morph_gradient`
  - 顶帽 `morph_tophat`
  - 黑帽 `morph_blackhat`
  - 开闭联合后处理 `morph_open_close`

新增测试：

- `test_open_close_morphology_returns_binary_image`
- `test_erosion_shrinks_binary_foreground`
- `test_dilation_expands_binary_foreground`

#### 4. 直方图均衡化是否只处理亮度

用户指出：直方图均衡化只是亮度直方图吗，是否要增加别的方式。

问题原因：

- 初始实现只在 YCrCb 的 Y 通道上做亮度直方图均衡化。
- 这个方案适合保留色彩，但选项不够丰富。

修复：

- 保留“亮度直方图均衡化”。
- 新增“CLAHE 局部均衡化”。
- 新增“RGB 通道均衡化”。
- 方法说明中明确三者区别和副作用。

新增测试：

- `test_clahe_and_color_histogram_methods_preserve_color_shape`

#### 5. 方法说明文字不够具体

用户指出页面上的方法说明可以更具体。

修复：

- 扩写 `METHOD_INFO` 中所有方法说明。
- 说明内容包括：
  - 算法作用。
  - 参数影响。
  - 适用场景。
  - 可能副作用。

#### 6. 亮度拉低出现类似反色效果

用户指出：亮度拉高是变亮，但拉低时有种反色效果，怀疑算法有问题。

问题原因：

- 亮度调整初始使用 `cv2.convertScaleAbs(image, alpha=1.0, beta=beta)`。
- `convertScaleAbs` 会执行绝对值转换。
- 例如 `20 - 80 = -60` 会变成 `60`，因此暗部被错误提亮，看起来像反色。

修复：

- 改为普通加法和裁剪：

```python
adjusted = image.astype(np.float32) + beta
output = np.clip(adjusted, 0, 255).astype(np.uint8)
```

新增测试：

- `test_brightness_decrease_clips_at_zero_without_absolute_value`

### 当前版本验证

当前版本测试数量为 20 个，覆盖：

- 核心算法。
- 方法元数据。
- 对比度语义。
- 亮度负偏移裁剪。
- 伪彩色和叠加显示。
- 形态学腐蚀和膨胀。
- Flask API。

## 测试方法

运行完整测试：

```powershell
cd version3.0
python -m unittest discover -s tests -v
```

运行 Python 编译检查：

```powershell
cd version3.0
python -m py_compile app.py app\__init__.py app\image_ops.py
```

## 当前状态

截至本 README 更新时：

- `run_server.bat` 已创建并验证可启动服务。
- 验证后已按要求关闭测试启动的后台服务。
- 完整测试通过。
- Python 编译检查通过。
- 首页启动验证返回 HTTP 200。
