# ImageProcessing

一个面向浏览器的综合图像处理项目集合，包含四套相互独立的实现：纯前端 Canvas 版本、Python 标准库 Web 版本、Flask 模块化版本，以及带工作台式界面的 Flask/OpenCV 版本。项目覆盖图像上传、预览、去噪、增强、边缘检测、分割、形态学处理、参数调节、结果展示与下载等常见流程。

![四个实现版本界面截图](images/project_screenshots_grid.png)

## 功能特性

- 图像上传与原图预览
- 原图与处理结果同屏对比
- 多种去噪方法：均值滤波、中值滤波、高斯滤波、双边滤波、非局部均值去噪等
- 多种增强方法：亮度调整、对比度增强、锐化、直方图均衡化、CLAHE、RGB 通道均衡化等
- 边缘检测：Sobel、Laplacian、Canny
- 图像分割：固定阈值、自适应阈值、Otsu 阈值
- 形态学处理：腐蚀、膨胀、开运算、闭运算等
- 处理结果下载
- 自动化测试覆盖核心图像处理逻辑

## 效果预览

### 图像去噪

![图像去噪效果](images/report_denoise_comparison.jpg)

### 图像增强

![图像增强效果](images/report_enhancement_comparison.jpg)

### 边缘检测

![边缘检测效果](images/report_edges_comparison.jpg)

### 分割与形态学

![分割和形态学效果](images/report_segmentation_morphology.jpg)

### 多种结果呈现方式

![结果呈现方式](images/report_v3_render_modes.jpg)

## 项目结构

```text
ImageProcessing/
├─ images/        # 示例图片、系统截图和处理结果展示图
├─ version0.0/    # Python http.server + OpenCV 实现
├─ version1.0/    # 纯前端 HTML/CSS/JavaScript + Canvas 实现
├─ version2.0/    # Flask + OpenCV 模块化实现
├─ version3.0/    # Flask + OpenCV 工作台式界面实现
└─ README.md
```

四个 `version*` 目录是相互独立的实现方案，数字仅用于区分目录，不表示版本递进关系。

## 四个实现版本

| 目录 | 技术栈 | 特点 |
|---|---|---|
| `version0.0/` | Python `http.server` + OpenCV + NumPy | 依赖少，结构轻量，提供上传、处理、展示、保存的基础闭环。 |
| `version1.0/` | HTML/CSS/JavaScript + Canvas | 不依赖后端服务，核心图像处理逻辑在浏览器端完成。 |
| `version2.0/` | Flask + OpenCV + NumPy + Pillow | 按灰度化、滤波、增强、边缘、分割等模块拆分，后端结构更清晰。 |
| `version3.0/` | Flask + OpenCV + NumPy | 工作台式界面，参数控制和结果呈现更完整，支持更丰富的处理方法。 |

## 快速开始

### 环境建议

Python 版本建议使用 3.10 或以上。OpenCV 相关版本可参考各子项目的 `requirements.txt`。

如果使用 Conda，可以先激活自己的图像处理环境，例如：

```powershell
conda activate image
```

### 运行 `version0.0`

```powershell
cd version0.0
python app.py
```

启动后访问终端输出的本地地址，默认从 `http://127.0.0.1:8000` 开始尝试。

### 运行 `version1.0`

```powershell
cd version1.0
npm start
```

然后在浏览器中访问：

```text
http://127.0.0.1:8765
```

也可以直接打开 `index.html` 查看页面，但使用本地服务更接近正常 Web 访问方式。

### 运行 `version2.0`

```powershell
cd version2.0
pip install -r requirements.txt
python app.py
```

或双击目录中的 `run_system.bat`。

### 运行 `version3.0`

```powershell
cd version3.0
pip install -r requirements.txt
python app.py
```

或双击目录中的 `run_server.bat`。默认访问地址为：

```text
http://127.0.0.1:5000
```

## 测试

各实现均带有对应测试，可分别运行：

```powershell
cd version0.0
python -m unittest discover -s tests
```

```powershell
cd version1.0
npm test
```

```powershell
cd version2.0
python -m unittest discover -s tests
```

```powershell
cd version3.0
python -m unittest discover -s tests
```

## 图片素材

`images/` 目录中包含：

- `sample*.jpg/png`：示例输入图像
- `screenshot*.png`：各实现的界面截图
- `report_*.jpg/png`：不同算法和界面的效果对比图

这些图片主要用于 README 展示和功能效果说明。

## 说明

本仓库保留了多个技术栈下的实现方式，适合用于比较浏览器端像素处理、OpenCV 后端处理、模块化 Flask 服务和更完整的图像处理工作台之间的差异。每个子项目都可以独立运行和测试。
