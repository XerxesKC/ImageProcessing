import { processors } from "./imageProcessing.js";

const categories = {
  basic: {
    label: "基础处理",
    methods: {
      grayscale: {
        label: "图像灰度化",
        description:
          "作用：把彩色图像转换为单通道灰度图，常用于降低计算量，并作为边缘检测、阈值分割等算法的预处理。算法：对每个像素按人眼亮度敏感度加权，gray = 0.299R + 0.587G + 0.114B，然后把 R、G、B 三个通道都设为该灰度值。",
        params: []
      }
    }
  },
  denoise: {
    label: "图像去噪",
    methods: {
      meanFilter: {
        label: "均值滤波",
        description:
          "作用：平滑随机噪声，让图像局部更均匀。算法：对每个像素取周围 size x size 邻域内所有像素的 RGB 通道平均值，再写回中心像素。核越大，平滑越强，但边缘和细节也越容易变模糊。",
        params: [{ key: "size", label: "核大小", min: 3, max: 15, step: 2, value: 3 }]
      },
      medianFilter: {
        label: "中值滤波",
        description:
          "作用：去除椒盐噪声、孤立亮点或暗点，同时比均值滤波更能保留边缘。算法：对每个像素分别收集邻域内 R、G、B 通道值，排序后取中位数作为新值。核越大，去噪越强，但小纹理会被抹平。",
        params: [{ key: "size", label: "核大小", min: 3, max: 15, step: 2, value: 3 }]
      },
      gaussianFilter: {
        label: "高斯滤波",
        description:
          "作用：自然地降低细小噪声，常作为边缘检测前的平滑步骤。算法：根据二维高斯函数生成卷积核，中心像素权重大，远处像素权重小；sigma 控制权重扩散范围。核大小和 sigma 越大，图像越平滑。",
        params: [
          { key: "size", label: "核大小", min: 3, max: 17, step: 2, value: 5 },
          { key: "sigma", label: "Sigma", min: 0.2, max: 6, step: 0.1, value: 1.2 }
        ]
      },
      bilateralFilter: {
        label: "双边滤波",
        description:
          "作用：在去噪时尽量保留边缘，适合人像、物体轮廓等不希望被模糊的图像。算法：同时计算空间距离权重和亮度差异权重，距离近且颜色相近的像素影响更大；空间 Sigma 控制邻域距离影响，灰度 Sigma 控制跨边缘平滑程度。",
        params: [
          { key: "size", label: "核大小", min: 3, max: 13, step: 2, value: 5 },
          { key: "sigmaSpace", label: "空间 Sigma", min: 1, max: 12, step: 0.5, value: 3 },
          { key: "sigmaRange", label: "灰度 Sigma", min: 5, max: 100, step: 1, value: 35 }
        ]
      }
    }
  },
  enhance: {
    label: "图像增强",
    methods: {
      adjustBrightnessContrast: {
        label: "亮度与对比度",
        description:
          "作用：调节整体明暗和明暗差异。算法：亮度是在 RGB 上做加减偏移；对比度围绕图像自身平均颜色拉伸，公式近似为 new = (pixel - mean) * contrast + mean + brightness。contrast 大于 1 时，暗于平均的区域更暗，亮于平均的区域更亮；小于 1 时整体更平。",
        params: [
          { key: "brightness", label: "亮度", min: -120, max: 120, step: 1, value: 0 },
          { key: "contrast", label: "对比度", min: 0.2, max: 3, step: 0.1, value: 1 }
        ]
      },
      sharpen: {
        label: "锐化增强",
        description:
          "作用：增强边缘和纹理，让图像看起来更清晰。算法：使用拉普拉斯型锐化卷积核，对中心像素加权增强，同时减去上下左右邻域像素。强度越高，边缘越突出，但噪声、颗粒和压缩痕迹也会被放大。",
        params: [{ key: "amount", label: "锐化强度", min: 0.2, max: 3, step: 0.1, value: 1 }]
      },
      histogramEqualization: {
        label: "直方图均衡化",
        description:
          "作用：提升低对比度图像的明暗层次。算法：统计图像亮度直方图，计算累计分布函数 CDF，把原亮度映射到更均匀分布的亮度范围，再按比例回写 RGB 以尽量保留色相。强度越高，黑白端点越容易被拉开，可能出现明显黑区、白区或噪声增强。",
        params: [{ key: "amount", label: "均衡强度", min: 0, max: 1, step: 0.05, value: 0.65 }]
      }
    }
  },
  edge: {
    label: "边缘检测",
    methods: {
      sobel: {
        label: "Sobel",
        description:
          "作用：检测图像中亮度变化明显的边缘。算法：先转灰度，再用 Sobel X 和 Sobel Y 两个 3x3 卷积核分别计算水平、垂直梯度，最后用 sqrt(Gx^2 + Gy^2) 得到边缘强度。结果越亮，表示该位置梯度越强。",
        params: []
      },
      laplacian: {
        label: "Laplacian",
        description:
          "作用：突出灰度突变和细小边缘。算法：先转灰度，再使用二阶导数卷积核检测亮度变化的加速度。它对细节和噪声都很敏感，因此噪声较多的图像建议先做高斯滤波。",
        params: []
      },
      canny: {
        label: "Canny",
        description:
          "作用：获得较细、较连续的边缘轮廓。算法：先高斯平滑降噪，再计算梯度方向和强度，随后做非极大值抑制细化边缘，最后用高低双阈值连接强边缘和可信弱边缘。低阈值越低，保留弱边缘越多；高阈值越高，边缘越严格。",
        params: [
          { key: "lowThreshold", label: "低阈值", min: 5, max: 180, step: 1, value: 35 },
          { key: "highThreshold", label: "高阈值", min: 20, max: 260, step: 1, value: 90 },
          { key: "sigma", label: "平滑 Sigma", min: 0.5, max: 4, step: 0.1, value: 1.2 }
        ]
      }
    }
  },
  segment: {
    label: "图像分割",
    methods: {
      fixedThreshold: {
        label: "固定阈值",
        description:
          "作用：把图像按亮度分成前景和背景。算法：先计算灰度亮度，如果亮度大于等于阈值就判为前景，否则判为背景；输出时前景保留原图颜色，背景置黑。适合光照均匀、目标和背景亮度差异明显的图像。",
        params: [{ key: "threshold", label: "阈值", min: 0, max: 255, step: 1, value: 128 }]
      },
      adaptiveThreshold: {
        label: "自适应阈值",
        description:
          "作用：在光照不均匀时进行分割。算法：对每个像素计算局部 blockSize x blockSize 邻域的平均亮度，再减去偏移 C 作为该像素自己的阈值；前景保留原图颜色，背景置黑。邻域越大，阈值越平滑；C 越大，前景判定越宽松。",
        params: [
          { key: "blockSize", label: "邻域大小", min: 3, max: 51, step: 2, value: 15 },
          { key: "c", label: "偏移 C", min: -30, max: 30, step: 1, value: 5 }
        ]
      },
      otsuThreshold: {
        label: "Otsu 阈值",
        description:
          "作用：自动寻找一个全局阈值，无需手动调节。算法：统计灰度直方图，遍历所有候选阈值，选择能让前景和背景类间方差最大的阈值；输出时前景保留原图颜色，背景置黑。适合双峰直方图，也就是目标和背景亮度分布分离明显的图像。",
        params: []
      },
      dilate: {
        label: "形态学膨胀",
        description:
          "作用：扩大分割出的前景区域，连接断裂边缘、填补小缝隙。算法：先按阈值生成二值 mask，再用 size x size 结构元扫描；只要邻域内存在前景，当前位置就变成前景。最后把处理后的 mask 应用回原图，前景显示原图颜色，背景置黑。",
        params: [
          { key: "threshold", label: "阈值", min: 0, max: 255, step: 1, value: 128 },
          { key: "size", label: "结构元大小", min: 3, max: 15, step: 2, value: 3 }
        ]
      },
      erode: {
        label: "形态学腐蚀",
        description:
          "作用：收缩分割出的前景区域，去掉小噪点、细小毛刺，或断开细弱连接。算法：先按阈值生成二值 mask，再用 size x size 结构元扫描；只有邻域全部保持前景时，当前位置才保留为前景。最后把处理后的 mask 应用回原图颜色。",
        params: [
          { key: "threshold", label: "阈值", min: 0, max: 255, step: 1, value: 128 },
          { key: "size", label: "结构元大小", min: 3, max: 15, step: 2, value: 3 }
        ]
      }
    }
  }
};

const fileInput = document.querySelector("#fileInput");
const categorySelect = document.querySelector("#categorySelect");
const methodSelect = document.querySelector("#methodSelect");
const parameters = document.querySelector("#parameters");
const methodTitle = document.querySelector("#methodTitle");
const methodDescription = document.querySelector("#methodDescription");
const resetButton = document.querySelector("#resetButton");
const downloadButton = document.querySelector("#downloadButton");
const originalCanvas = document.querySelector("#originalCanvas");
const processedCanvas = document.querySelector("#processedCanvas");
const originalContext = originalCanvas.getContext("2d", { willReadFrequently: true });
const processedContext = processedCanvas.getContext("2d", { willReadFrequently: true });

let originalImageData = null;
let currentObjectUrl = null;

function populateCategories() {
  categorySelect.innerHTML = Object.entries(categories)
    .map(([key, category]) => `<option value="${key}">${category.label}</option>`)
    .join("");
  populateMethods();
}

function populateMethods() {
  const category = categories[categorySelect.value];
  methodSelect.innerHTML = Object.entries(category.methods)
    .map(([key, method]) => `<option value="${key}">${method.label}</option>`)
    .join("");
  renderParameters();
}

function selectedMethod() {
  return categories[categorySelect.value].methods[methodSelect.value];
}

function renderParameters() {
  const method = selectedMethod();
  parameters.innerHTML = "";
  for (const param of method.params) {
    const row = document.createElement("label");
    row.className = "parameter";
    row.innerHTML = `
      ${param.label}
      <div class="parameter-row">
        <input type="range" min="${param.min}" max="${param.max}" step="${param.step}" value="${param.value}" data-key="${param.key}">
        <span>${param.value}</span>
      </div>
    `;
    const input = row.querySelector("input");
    const value = row.querySelector("span");
    input.addEventListener("input", () => {
      value.textContent = input.value;
      processImage();
    });
    parameters.append(row);
  }
  updateDescription();
  processImage();
}

function updateDescription() {
  const method = selectedMethod();
  methodTitle.textContent = method.label;
  methodDescription.textContent = method.description;
}

function currentOptions() {
  const options = {};
  for (const input of parameters.querySelectorAll("input")) {
    options[input.dataset.key] = Number(input.value);
  }
  return options;
}

function drawContained(context, canvas, image) {
  const maxWidth = 1400;
  const scale = Math.min(1, maxWidth / image.width);
  canvas.width = Math.round(image.width * scale);
  canvas.height = Math.round(image.height * scale);
  context.clearRect(0, 0, canvas.width, canvas.height);
  context.drawImage(image, 0, 0, canvas.width, canvas.height);
}

function processImage() {
  if (!originalImageData) return;
  const processor = processors[methodSelect.value];
  const result = processor(originalImageData, currentOptions());
  processedCanvas.width = result.width;
  processedCanvas.height = result.height;
  processedContext.putImageData(new ImageData(result.data, result.width, result.height), 0, 0);
  downloadButton.disabled = false;
}

function loadImage(file) {
  if (currentObjectUrl) URL.revokeObjectURL(currentObjectUrl);
  currentObjectUrl = URL.createObjectURL(file);
  const img = new Image();
  img.onload = () => {
    drawContained(originalContext, originalCanvas, img);
    originalImageData = originalContext.getImageData(0, 0, originalCanvas.width, originalCanvas.height);
    processImage();
  };
  img.src = currentObjectUrl;
}

fileInput.addEventListener("change", (event) => {
  const [file] = event.target.files;
  if (file) loadImage(file);
});

categorySelect.addEventListener("change", populateMethods);
methodSelect.addEventListener("change", renderParameters);

resetButton.addEventListener("click", () => {
  renderParameters();
});

downloadButton.addEventListener("click", () => {
  const link = document.createElement("a");
  link.download = `${methodSelect.value}-processed.png`;
  link.href = processedCanvas.toDataURL("image/png");
  link.click();
});

populateCategories();
