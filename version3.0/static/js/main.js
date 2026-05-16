const displayParams = [
  {
    key: "renderMode",
    label: "结果呈现",
    type: "select",
    value: "native",
    options: [
      { value: "native", label: "原始灰度/二值" },
      { value: "color_map", label: "伪彩色增强" },
      { value: "overlay", label: "彩色叠加原图" },
    ],
  },
  { key: "overlayAlpha", label: "叠加强度", min: 0.05, max: 0.95, step: 0.05, value: 0.55 },
];

const morphParams = [
  { key: "threshold", label: "二值化阈值", min: 0, max: 255, step: 1, value: 127 },
  { key: "kernel", label: "结构元素大小", min: 3, max: 31, step: 2, value: 3 },
  { key: "iterations", label: "迭代次数", min: 1, max: 8, step: 1, value: 1 },
  ...displayParams,
];

const methodConfig = {
  grayscale: { params: [...displayParams] },
  mean: { params: [{ key: "kernel", label: "核大小", min: 3, max: 31, step: 2, value: 5 }] },
  median: { params: [{ key: "kernel", label: "核大小", min: 3, max: 31, step: 2, value: 5 }] },
  gaussian: {
    params: [
      { key: "kernel", label: "核大小", min: 3, max: 31, step: 2, value: 5 },
      { key: "sigma", label: "Sigma", min: 0, max: 10, step: 0.1, value: 1 },
    ],
  },
  bilateral: {
    params: [
      { key: "diameter", label: "滤波直径", min: 3, max: 21, step: 2, value: 7 },
      { key: "sigmaColor", label: "颜色 Sigma", min: 1, max: 200, step: 1, value: 60 },
      { key: "sigmaSpace", label: "空间 Sigma", min: 1, max: 200, step: 1, value: 60 },
    ],
  },
  brightness: { params: [{ key: "beta", label: "亮度偏移", min: -120, max: 120, step: 1, value: 30 }] },
  contrast: { params: [{ key: "alpha", label: "对比度倍率", min: 0.1, max: 3, step: 0.1, value: 1.25 }] },
  sharpen: { params: [{ key: "amount", label: "锐化强度", min: 0, max: 3, step: 0.1, value: 1 }] },
  hist_equalization: { params: [] },
  clahe: {
    params: [
      { key: "clipLimit", label: "对比度限制", min: 0.5, max: 10, step: 0.1, value: 2 },
      { key: "tileGrid", label: "局部网格数", min: 2, max: 16, step: 1, value: 8 },
    ],
  },
  color_hist_equalization: { params: [] },
  sobel: { params: [{ key: "kernel", label: "核大小", min: 3, max: 7, step: 2, value: 3 }, ...displayParams] },
  laplacian: { params: [{ key: "kernel", label: "核大小", min: 1, max: 7, step: 2, value: 3 }, ...displayParams] },
  canny: {
    params: [
      { key: "lower", label: "低阈值", min: 0, max: 255, step: 1, value: 80 },
      { key: "upper", label: "高阈值", min: 0, max: 255, step: 1, value: 160 },
      ...displayParams,
    ],
  },
  threshold: { params: [{ key: "threshold", label: "固定阈值", min: 0, max: 255, step: 1, value: 127 }, ...displayParams] },
  adaptive_threshold: {
    params: [
      { key: "blockSize", label: "邻域大小", min: 3, max: 51, step: 2, value: 11 },
      { key: "c", label: "常数 C", min: -20, max: 20, step: 1, value: 2 },
      ...displayParams,
    ],
  },
  otsu: { params: [...displayParams] },
  erode: { params: morphParams },
  dilate: { params: morphParams },
  morph_open: { params: morphParams },
  morph_close: { params: morphParams },
  morph_gradient: { params: morphParams },
  morph_tophat: { params: morphParams },
  morph_blackhat: { params: morphParams },
  morph_open_close: { params: morphParams },
};

const elements = {
  imageInput: document.querySelector("#imageInput"),
  fileName: document.querySelector("#fileName"),
  methodSelect: document.querySelector("#methodSelect"),
  paramsPanel: document.querySelector("#paramsPanel"),
  processButton: document.querySelector("#processButton"),
  downloadButton: document.querySelector("#downloadButton"),
  originalPreview: document.querySelector("#originalPreview"),
  processedPreview: document.querySelector("#processedPreview"),
  originalEmpty: document.querySelector("#originalEmpty"),
  processedEmpty: document.querySelector("#processedEmpty"),
  methodTitle: document.querySelector("#methodTitle"),
  methodDescription: document.querySelector("#methodDescription"),
  status: document.querySelector("#status"),
};

let selectedFile = null;
let processedDataUrl = "";
let methods = {};

function setStatus(message) {
  elements.status.textContent = message;
}

function groupMethods(methodMap) {
  return Object.entries(methodMap).reduce((groups, [key, info]) => {
    if (!groups[info.category]) groups[info.category] = [];
    groups[info.category].push([key, info]);
    return groups;
  }, {});
}

function populateMethods() {
  elements.methodSelect.innerHTML = "";
  const groups = groupMethods(methods);
  Object.entries(groups).forEach(([category, entries]) => {
    const optgroup = document.createElement("optgroup");
    optgroup.label = category;
    entries.forEach(([key, info]) => {
      const option = document.createElement("option");
      option.value = key;
      option.textContent = info.label;
      optgroup.appendChild(option);
    });
    elements.methodSelect.appendChild(optgroup);
  });
}

function createRangeParam(param) {
  const row = document.createElement("label");
  row.className = "param-row";
  row.dataset.param = param.key;

  const header = document.createElement("header");
  const title = document.createElement("strong");
  title.className = "text-sm text-slate-200";
  title.textContent = param.label;
  const value = document.createElement("span");
  value.textContent = param.value;
  header.append(title, value);

  const range = document.createElement("input");
  range.className = "range-input";
  range.type = "range";
  range.min = param.min;
  range.max = param.max;
  range.step = param.step;
  range.value = param.value;
  range.name = param.key;
  range.addEventListener("input", () => {
    value.textContent = range.value;
  });

  row.append(header, range);
  return row;
}

function createSelectParam(param) {
  const row = document.createElement("label");
  row.className = "param-row";
  row.dataset.param = param.key;

  const header = document.createElement("header");
  const title = document.createElement("strong");
  title.className = "text-sm text-slate-200";
  title.textContent = param.label;
  header.append(title);

  const select = document.createElement("select");
  select.className = "select-input";
  select.name = param.key;
  param.options.forEach((option) => {
    const item = document.createElement("option");
    item.value = option.value;
    item.textContent = option.label;
    if (option.value === param.value) item.selected = true;
    select.appendChild(item);
  });

  row.append(header, select);
  return row;
}

function renderParams() {
  const method = elements.methodSelect.value;
  const config = methodConfig[method] || { params: [] };
  elements.paramsPanel.innerHTML = "";

  const label = document.createElement("div");
  label.className = "control-label";
  label.textContent = "参数与显示";
  elements.paramsPanel.appendChild(label);

  if (config.params.length === 0) {
    const empty = document.createElement("p");
    empty.className = "text-sm leading-6 text-slate-400";
    empty.textContent = "该方法无需额外参数。";
    elements.paramsPanel.appendChild(empty);
  }

  config.params.forEach((param) => {
    const node = param.type === "select" ? createSelectParam(param) : createRangeParam(param);
    elements.paramsPanel.appendChild(node);
  });

  const info = methods[method];
  if (info) {
    elements.methodTitle.textContent = info.label;
    elements.methodDescription.textContent = info.description;
  }
}

function currentParams() {
  const params = {};
  elements.paramsPanel.querySelectorAll("input[type='range']").forEach((input) => {
    params[input.name] = Number(input.value);
  });
  elements.paramsPanel.querySelectorAll("select").forEach((select) => {
    params[select.name] = select.value;
  });
  return params;
}

function showImage(img, empty, src) {
  img.src = src;
  img.classList.add("is-visible");
  empty.style.display = "none";
}

async function loadMethods() {
  const response = await fetch("/methods");
  const payload = await response.json();
  methods = payload.methods;
  populateMethods();
  renderParams();
}

elements.imageInput.addEventListener("change", () => {
  const [file] = elements.imageInput.files;
  if (!file) return;
  selectedFile = file;
  elements.fileName.textContent = file.name;
  processedDataUrl = "";
  elements.downloadButton.disabled = true;
  elements.processedPreview.classList.remove("is-visible");
  elements.processedEmpty.style.display = "block";
  showImage(elements.originalPreview, elements.originalEmpty, URL.createObjectURL(file));
  setStatus("图像已载入");
});

elements.methodSelect.addEventListener("change", renderParams);

elements.processButton.addEventListener("click", async () => {
  if (!selectedFile) {
    setStatus("请先上传图像");
    return;
  }

  const form = new FormData();
  form.append("image", selectedFile);
  form.append("method", elements.methodSelect.value);
  form.append("params", JSON.stringify(currentParams()));

  setStatus("正在处理...");
  elements.processButton.disabled = true;
  try {
    const response = await fetch("/process", { method: "POST", body: form });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "处理失败");
    processedDataUrl = payload.image;
    showImage(elements.processedPreview, elements.processedEmpty, processedDataUrl);
    elements.downloadButton.disabled = false;
    elements.methodTitle.textContent = payload.label;
    elements.methodDescription.textContent = payload.description;
    setStatus(`${payload.label} 已完成`);
  } catch (error) {
    setStatus(error.message);
  } finally {
    elements.processButton.disabled = false;
  }
});

elements.downloadButton.addEventListener("click", () => {
  if (!processedDataUrl) return;
  const link = document.createElement("a");
  link.href = processedDataUrl;
  link.download = `processed-${elements.methodSelect.value}.png`;
  document.body.appendChild(link);
  link.click();
  link.remove();
});

loadMethods()
  .then(() => {
    if (window.lucide) window.lucide.createIcons();
  })
  .catch(() => setStatus("方法列表加载失败"));
