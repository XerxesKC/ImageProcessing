const state = {
  catalog: null,
  category: null,
  method: null,
  uploaded: null,
  latestDownload: null,
};

const nodes = {
  imageInput: document.querySelector("#imageInput"),
  downloadButton: document.querySelector("#downloadButton"),
  categoryTabs: document.querySelector("#categoryTabs"),
  methodSelect: document.querySelector("#methodSelect"),
  paramsPanel: document.querySelector("#paramsPanel"),
  methodDescription: document.querySelector("#methodDescription"),
  processButton: document.querySelector("#processButton"),
  statusText: document.querySelector("#statusText"),
  sourceImage: document.querySelector("#sourceImage"),
  resultImage: document.querySelector("#resultImage"),
  sourceMeta: document.querySelector("#sourceMeta"),
  resultMeta: document.querySelector("#resultMeta"),
  summaryTitle: document.querySelector("#summaryTitle"),
  summaryText: document.querySelector("#summaryText"),
};

function setStatus(message, isError = false) {
  nodes.statusText.textContent = message;
  nodes.statusText.classList.toggle("error", isError);
}

function imageStageFor(img) {
  return img.closest(".image-stage");
}

function setImage(img, url) {
  img.src = `${url}?t=${Date.now()}`;
  imageStageFor(img).classList.add("has-image");
}

function currentCategory() {
  return state.catalog.categories.find((item) => item.id === state.category);
}

function currentMethod() {
  return currentCategory().methods.find((item) => item.id === state.method);
}

function renderCategories() {
  nodes.categoryTabs.innerHTML = "";
  state.catalog.categories.forEach((category) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = category.label;
    button.className = category.id === state.category ? "active" : "";
    button.addEventListener("click", () => {
      state.category = category.id;
      state.method = currentCategory().methods[0].id;
      renderAllControls();
    });
    nodes.categoryTabs.appendChild(button);
  });
}

function renderMethods() {
  nodes.methodSelect.innerHTML = "";
  currentCategory().methods.forEach((method) => {
    const option = document.createElement("option");
    option.value = method.id;
    option.textContent = method.name;
    nodes.methodSelect.appendChild(option);
  });
  nodes.methodSelect.value = state.method;
}

function optionLabel(option) {
  if (typeof option === "object") {
    return option.label;
  }
  return String(option);
}

function optionValue(option) {
  if (typeof option === "object") {
    return option.value;
  }
  return option;
}

function renderParam(param) {
  const wrapper = document.createElement("div");
  wrapper.className = param.type === "checkbox" ? "checkbox-control" : "param-control";
  wrapper.dataset.param = param.id;
  wrapper.dataset.type = param.type;

  if (param.type === "checkbox") {
    const input = document.createElement("input");
    input.type = "checkbox";
    input.checked = Boolean(param.default);
    const label = document.createElement("label");
    label.textContent = param.label;
    wrapper.append(input, label);
    return wrapper;
  }

  const row = document.createElement("div");
  row.className = "param-row";
  const label = document.createElement("label");
  label.textContent = param.label;
  row.appendChild(label);

  if (param.type === "range") {
    const value = document.createElement("span");
    value.className = "param-value";
    value.textContent = param.default;
    row.appendChild(value);
    const input = document.createElement("input");
    input.type = "range";
    input.min = param.min;
    input.max = param.max;
    input.step = param.step ?? 1;
    input.value = param.default;
    input.addEventListener("input", () => {
      value.textContent = input.value;
    });
    wrapper.append(row, input);
    return wrapper;
  }

  const select = document.createElement("select");
  param.options.forEach((item) => {
    const option = document.createElement("option");
    option.value = optionValue(item);
    option.textContent = optionLabel(item);
    select.appendChild(option);
  });
  select.value = param.default;
  wrapper.append(row, select);
  return wrapper;
}

function renderParams() {
  nodes.paramsPanel.innerHTML = "";
  const params = currentMethod().params || [];
  if (params.length === 0) {
    const empty = document.createElement("p");
    empty.className = "status-text";
    empty.textContent = "该方法无需额外参数。";
    nodes.paramsPanel.appendChild(empty);
    return;
  }
  params.forEach((param) => nodes.paramsPanel.appendChild(renderParam(param)));
}

function renderDescription() {
  nodes.methodDescription.textContent = currentMethod().description;
}

function renderAllControls() {
  renderCategories();
  renderMethods();
  renderParams();
  renderDescription();
}

function collectParams() {
  const params = {};
  document.querySelectorAll("[data-param]").forEach((wrapper) => {
    const id = wrapper.dataset.param;
    const type = wrapper.dataset.type;
    const input = wrapper.querySelector("input, select");
    if (type === "checkbox") {
      params[id] = input.checked;
    } else if (type === "range") {
      params[id] = Number(input.value);
    } else {
      const numeric = Number(input.value);
      params[id] = Number.isNaN(numeric) ? input.value : numeric;
    }
  });
  return params;
}

async function loadCatalog() {
  const response = await fetch("/api/methods");
  state.catalog = await response.json();
  state.category = state.catalog.categories[0].id;
  state.method = state.catalog.categories[0].methods[0].id;
  renderAllControls();
}

async function uploadImage(file) {
  const form = new FormData();
  form.append("image", file);
  setStatus("正在上传图像...");
  const response = await fetch("/api/upload", { method: "POST", body: form });
  const payload = await response.json();
  if (!payload.success) {
    throw new Error(payload.error || "上传失败。");
  }
  state.uploaded = payload;
  state.latestDownload = null;
  setImage(nodes.sourceImage, payload.url);
  imageStageFor(nodes.resultImage).classList.remove("has-image");
  nodes.sourceMeta.textContent = `${payload.width} x ${payload.height}`;
  nodes.resultMeta.textContent = "等待处理";
  nodes.processButton.disabled = false;
  nodes.downloadButton.classList.add("disabled");
  nodes.downloadButton.setAttribute("aria-disabled", "true");
  nodes.downloadButton.href = "#";
  nodes.summaryTitle.textContent = "尚未处理";
  nodes.summaryText.textContent = "选择算法并应用处理后，这里会显示方法、输出模式和关键参数。";
  setStatus(`已上传：${payload.original_name}`);
}

async function processImage() {
  if (!state.uploaded) {
    setStatus("请先上传一张图像。", true);
    return;
  }
  const method = currentMethod();
  nodes.processButton.disabled = true;
  setStatus("正在处理图像...");
  try {
    const response = await fetch("/api/process", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        filename: state.uploaded.filename,
        category: state.category,
        method: state.method,
        params: collectParams(),
      }),
    });
    const payload = await response.json();
    if (!payload.success) {
      throw new Error(payload.error || "处理失败。");
    }
    setImage(nodes.resultImage, payload.result_url);
    nodes.resultMeta.textContent = payload.output_mode;
    nodes.downloadButton.href = payload.download_url;
    nodes.downloadButton.classList.remove("disabled");
    nodes.downloadButton.setAttribute("aria-disabled", "false");
    nodes.summaryTitle.textContent = payload.method_name;
    nodes.summaryText.textContent = `${payload.description} 当前显示模式：${payload.output_mode}。参数：${JSON.stringify(payload.params_used)}`;
    setStatus(`已完成：${method.name}`);
  } catch (error) {
    setStatus(error.message, true);
  } finally {
    nodes.processButton.disabled = false;
  }
}

nodes.methodSelect.addEventListener("change", () => {
  state.method = nodes.methodSelect.value;
  renderParams();
  renderDescription();
});

nodes.imageInput.addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) {
    return;
  }
  try {
    await uploadImage(file);
  } catch (error) {
    setStatus(error.message, true);
  }
});

nodes.downloadButton.addEventListener("click", (event) => {
  if (nodes.downloadButton.classList.contains("disabled")) {
    event.preventDefault();
  }
});

nodes.processButton.addEventListener("click", processImage);

loadCatalog().catch((error) => setStatus(`方法配置加载失败：${error.message}`, true));
