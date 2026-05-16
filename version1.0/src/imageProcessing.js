const clamp = (value) => Math.max(0, Math.min(255, Math.round(value)));

const copyImage = (image) => ({
  width: image.width,
  height: image.height,
  data: new Uint8ClampedArray(image.data)
});

const blankLike = (image) => ({
  width: image.width,
  height: image.height,
  data: new Uint8ClampedArray(image.data.length)
});

const indexOf = (image, x, y) => (y * image.width + x) * 4;

const clampCoord = (value, max) => Math.max(0, Math.min(max - 1, value));

const luminanceAt = (image, x, y) => {
  const i = indexOf(image, clampCoord(x, image.width), clampCoord(y, image.height));
  return 0.299 * image.data[i] + 0.587 * image.data[i + 1] + 0.114 * image.data[i + 2];
};

const channelAt = (image, x, y, channel) => {
  const i = indexOf(image, clampCoord(x, image.width), clampCoord(y, image.height));
  return image.data[i + channel];
};

const setGray = (target, x, y, value, alpha = 255) => {
  const i = indexOf(target, x, y);
  const gray = clamp(value);
  target.data[i] = gray;
  target.data[i + 1] = gray;
  target.data[i + 2] = gray;
  target.data[i + 3] = alpha;
};

const applyMaskToColor = (image, mask) => {
  const output = blankLike(image);
  for (let i = 0; i < image.data.length; i += 4) {
    const foreground = mask.data[i] >= 128;
    output.data[i] = foreground ? image.data[i] : 0;
    output.data[i + 1] = foreground ? image.data[i + 1] : 0;
    output.data[i + 2] = foreground ? image.data[i + 2] : 0;
    output.data[i + 3] = image.data[i + 3];
  }
  return output;
};

const fixedThresholdMask = (image, threshold = 128) => {
  const src = grayscale(image);
  const output = blankLike(src);
  for (let y = 0; y < src.height; y += 1) {
    for (let x = 0; x < src.width; x += 1) {
      setGray(output, x, y, luminanceAt(src, x, y) >= threshold ? 255 : 0);
    }
  }
  return output;
};

const morphMask = (mask, options = {}, mode = "dilate") => {
  const output = blankLike(mask);
  const size = oddSize(options.size, 3);
  const radius = Math.floor(size / 2);
  for (let y = 0; y < mask.height; y += 1) {
    for (let x = 0; x < mask.width; x += 1) {
      let value = mode === "dilate" ? 0 : 255;
      for (let ky = -radius; ky <= radius; ky += 1) {
        for (let kx = -radius; kx <= radius; kx += 1) {
          const nx = x + kx;
          const ny = y + ky;
          const sample = nx < 0 || ny < 0 || nx >= mask.width || ny >= mask.height ? 0 : luminanceAt(mask, nx, ny);
          value = mode === "dilate" ? Math.max(value, sample) : Math.min(value, sample);
        }
      }
      setGray(output, x, y, value >= 128 ? 255 : 0);
    }
  }
  return output;
};

const oddSize = (value, fallback = 3) => {
  const size = Math.max(3, Math.round(Number(value) || fallback));
  return size % 2 === 0 ? size + 1 : size;
};

const gaussianKernel = (size, sigma) => {
  const radius = Math.floor(size / 2);
  const kernel = [];
  let sum = 0;
  for (let y = -radius; y <= radius; y += 1) {
    for (let x = -radius; x <= radius; x += 1) {
      const value = Math.exp(-(x * x + y * y) / (2 * sigma * sigma));
      kernel.push(value);
      sum += value;
    }
  }
  return kernel.map((value) => value / sum);
};

const convolveGray = (image, kernel, size, divisor = 1, offset = 0) => {
  const src = grayscale(image);
  const output = blankLike(src);
  const radius = Math.floor(size / 2);
  for (let y = 0; y < src.height; y += 1) {
    for (let x = 0; x < src.width; x += 1) {
      let value = 0;
      let k = 0;
      for (let ky = -radius; ky <= radius; ky += 1) {
        for (let kx = -radius; kx <= radius; kx += 1) {
          value += luminanceAt(src, x + kx, y + ky) * kernel[k];
          k += 1;
        }
      }
      setGray(output, x, y, value / divisor + offset, src.data[indexOf(src, x, y) + 3]);
    }
  }
  return output;
};

const convolveColor = (image, kernel, size, divisor = 1, offset = 0) => {
  const output = blankLike(image);
  const radius = Math.floor(size / 2);
  for (let y = 0; y < image.height; y += 1) {
    for (let x = 0; x < image.width; x += 1) {
      const target = indexOf(image, x, y);
      for (let channel = 0; channel < 3; channel += 1) {
        let value = 0;
        let k = 0;
        for (let ky = -radius; ky <= radius; ky += 1) {
          for (let kx = -radius; kx <= radius; kx += 1) {
            value += channelAt(image, x + kx, y + ky, channel) * kernel[k];
            k += 1;
          }
        }
        output.data[target + channel] = clamp(value / divisor + offset);
      }
      output.data[target + 3] = image.data[target + 3];
    }
  }
  return output;
};

export function grayscale(image) {
  const output = blankLike(image);
  for (let i = 0; i < image.data.length; i += 4) {
    const gray = clamp(0.299 * image.data[i] + 0.587 * image.data[i + 1] + 0.114 * image.data[i + 2]);
    output.data[i] = gray;
    output.data[i + 1] = gray;
    output.data[i + 2] = gray;
    output.data[i + 3] = image.data[i + 3];
  }
  return output;
}

export function meanFilter(image, options = {}) {
  const size = oddSize(options.size, 3);
  const area = size * size;
  return convolveColor(image, new Array(area).fill(1), size, area);
}

export function medianFilter(image, options = {}) {
  const output = blankLike(image);
  const size = oddSize(options.size, 3);
  const radius = Math.floor(size / 2);
  for (let y = 0; y < image.height; y += 1) {
    for (let x = 0; x < image.width; x += 1) {
      const target = indexOf(image, x, y);
      for (let channel = 0; channel < 3; channel += 1) {
        const values = [];
        for (let ky = -radius; ky <= radius; ky += 1) {
          for (let kx = -radius; kx <= radius; kx += 1) values.push(channelAt(image, x + kx, y + ky, channel));
        }
        values.sort((a, b) => a - b);
        output.data[target + channel] = values[Math.floor(values.length / 2)];
      }
      output.data[target + 3] = image.data[target + 3];
    }
  }
  return output;
}

export function gaussianFilter(image, options = {}) {
  const size = oddSize(options.size, 5);
  const sigma = Math.max(0.1, Number(options.sigma) || 1.2);
  return convolveColor(image, gaussianKernel(size, sigma), size);
}

export function bilateralFilter(image, options = {}) {
  const output = blankLike(image);
  const size = oddSize(options.size, 5);
  const sigmaSpace = Math.max(0.1, Number(options.sigmaSpace) || 3);
  const sigmaRange = Math.max(1, Number(options.sigmaRange) || 35);
  const radius = Math.floor(size / 2);
  for (let y = 0; y < image.height; y += 1) {
    for (let x = 0; x < image.width; x += 1) {
      const center = luminanceAt(image, x, y);
      const sums = [0, 0, 0];
      let weightSum = 0;
      for (let ky = -radius; ky <= radius; ky += 1) {
        for (let kx = -radius; kx <= radius; kx += 1) {
          const sample = luminanceAt(image, x + kx, y + ky);
          const spatial = Math.exp(-(kx * kx + ky * ky) / (2 * sigmaSpace * sigmaSpace));
          const range = Math.exp(-((sample - center) ** 2) / (2 * sigmaRange * sigmaRange));
          const weight = spatial * range;
          for (let channel = 0; channel < 3; channel += 1) {
            sums[channel] += channelAt(image, x + kx, y + ky, channel) * weight;
          }
          weightSum += weight;
        }
      }
      const target = indexOf(image, x, y);
      for (let channel = 0; channel < 3; channel += 1) output.data[target + channel] = clamp(sums[channel] / weightSum);
      output.data[target + 3] = image.data[target + 3];
    }
  }
  return output;
}

export function adjustBrightnessContrast(image, options = {}) {
  const brightness = Number(options.brightness) || 0;
  const contrast = Number(options.contrast) || 1;
  const output = copyImage(image);
  const means = [0, 0, 0];
  const pixelCount = image.width * image.height;
  for (let i = 0; i < image.data.length; i += 4) {
    means[0] += image.data[i];
    means[1] += image.data[i + 1];
    means[2] += image.data[i + 2];
  }
  means[0] /= pixelCount;
  means[1] /= pixelCount;
  means[2] /= pixelCount;
  for (let i = 0; i < output.data.length; i += 4) {
    output.data[i] = clamp((output.data[i] - means[0]) * contrast + means[0] + brightness);
    output.data[i + 1] = clamp((output.data[i + 1] - means[1]) * contrast + means[1] + brightness);
    output.data[i + 2] = clamp((output.data[i + 2] - means[2]) * contrast + means[2] + brightness);
  }
  return output;
}

export function sharpen(image, options = {}) {
  const amount = Math.max(0, Number(options.amount) || 1);
  const kernel = [0, -amount, 0, -amount, 1 + 4 * amount, -amount, 0, -amount, 0];
  return convolveColor(image, kernel, 3);
}

export function histogramEqualization(image, options = {}) {
  const amount = Math.max(0, Math.min(1, Number(options.amount ?? 1)));
  const output = blankLike(image);
  const histogram = new Array(256).fill(0);
  const luminanceValues = new Uint8ClampedArray(image.width * image.height);
  for (let i = 0, p = 0; i < image.data.length; i += 4, p += 1) {
    const value = clamp(0.299 * image.data[i] + 0.587 * image.data[i + 1] + 0.114 * image.data[i + 2]);
    luminanceValues[p] = value;
    histogram[value] += 1;
  }
  const cdf = [];
  let cumulative = 0;
  for (let i = 0; i < 256; i += 1) {
    cumulative += histogram[i];
    cdf[i] = cumulative;
  }
  const cdfMin = cdf.find((value) => value > 0) || 0;
  const total = image.width * image.height;
  for (let y = 0; y < image.height; y += 1) {
    for (let x = 0; x < image.width; x += 1) {
      const target = indexOf(image, x, y);
      const value = luminanceValues[y * image.width + x];
      const equalized = ((cdf[value] - cdfMin) / Math.max(1, total - cdfMin)) * 255;
      const targetLuminance = value * (1 - amount) + equalized * amount;
      const scale = value === 0 ? 0 : targetLuminance / value;
      output.data[target] = clamp(image.data[target] * scale);
      output.data[target + 1] = clamp(image.data[target + 1] * scale);
      output.data[target + 2] = clamp(image.data[target + 2] * scale);
      output.data[target + 3] = image.data[target + 3];
    }
  }
  return output;
}

export function sobel(image) {
  const src = grayscale(image);
  const output = blankLike(src);
  const gx = [-1, 0, 1, -2, 0, 2, -1, 0, 1];
  const gy = [-1, -2, -1, 0, 0, 0, 1, 2, 1];
  for (let y = 0; y < src.height; y += 1) {
    for (let x = 0; x < src.width; x += 1) {
      let sx = 0;
      let sy = 0;
      let k = 0;
      for (let ky = -1; ky <= 1; ky += 1) {
        for (let kx = -1; kx <= 1; kx += 1) {
          const value = luminanceAt(src, x + kx, y + ky);
          sx += value * gx[k];
          sy += value * gy[k];
          k += 1;
        }
      }
      setGray(output, x, y, Math.hypot(sx, sy));
    }
  }
  return output;
}

export function laplacian(image) {
  return convolveGray(image, [0, -1, 0, -1, 4, -1, 0, -1, 0], 3);
}

export function canny(image, options = {}) {
  const blurred = gaussianFilter(image, { size: 5, sigma: Number(options.sigma) || 1.2 });
  const width = blurred.width;
  const height = blurred.height;
  const magnitude = new Float32Array(width * height);
  const angle = new Float32Array(width * height);
  const gx = [-1, 0, 1, -2, 0, 2, -1, 0, 1];
  const gy = [-1, -2, -1, 0, 0, 0, 1, 2, 1];
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      let sx = 0;
      let sy = 0;
      let k = 0;
      for (let ky = -1; ky <= 1; ky += 1) {
        for (let kx = -1; kx <= 1; kx += 1) {
          const value = luminanceAt(blurred, x + kx, y + ky);
          sx += value * gx[k];
          sy += value * gy[k];
          k += 1;
        }
      }
      const p = y * width + x;
      magnitude[p] = Math.hypot(sx, sy);
      angle[p] = Math.atan2(sy, sx);
    }
  }
  const suppressed = new Float32Array(width * height);
  for (let y = 1; y < height - 1; y += 1) {
    for (let x = 1; x < width - 1; x += 1) {
      const p = y * width + x;
      const degrees = ((angle[p] * 180) / Math.PI + 180) % 180;
      let q;
      let r;
      if (degrees < 22.5 || degrees >= 157.5) {
        q = magnitude[p + 1];
        r = magnitude[p - 1];
      } else if (degrees < 67.5) {
        q = magnitude[p + width + 1];
        r = magnitude[p - width - 1];
      } else if (degrees < 112.5) {
        q = magnitude[p + width];
        r = magnitude[p - width];
      } else {
        q = magnitude[p - width + 1];
        r = magnitude[p + width - 1];
      }
      suppressed[p] = magnitude[p] >= q && magnitude[p] >= r ? magnitude[p] : 0;
    }
  }
  const high = Number(options.highThreshold) || 90;
  const low = Number(options.lowThreshold) || 35;
  const output = blankLike(blurred);
  const strong = [];
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const p = y * width + x;
      if (suppressed[p] >= high) {
        output.data[p * 4] = output.data[p * 4 + 1] = output.data[p * 4 + 2] = 255;
        output.data[p * 4 + 3] = 255;
        strong.push(p);
      } else if (suppressed[p] >= low) {
        output.data[p * 4] = output.data[p * 4 + 1] = output.data[p * 4 + 2] = 80;
        output.data[p * 4 + 3] = 255;
      } else {
        output.data[p * 4 + 3] = 255;
      }
    }
  }
  while (strong.length) {
    const p = strong.pop();
    const x = p % width;
    const y = Math.floor(p / width);
    for (let ky = -1; ky <= 1; ky += 1) {
      for (let kx = -1; kx <= 1; kx += 1) {
        const nx = x + kx;
        const ny = y + ky;
        if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
        const np = ny * width + nx;
        if (output.data[np * 4] === 80) {
          output.data[np * 4] = output.data[np * 4 + 1] = output.data[np * 4 + 2] = 255;
          strong.push(np);
        }
      }
    }
  }
  for (let i = 0; i < output.data.length; i += 4) {
    if (output.data[i] !== 255) output.data[i] = output.data[i + 1] = output.data[i + 2] = 0;
    output.data[i + 3] = 255;
  }
  return output;
}

export function fixedThreshold(image, options = {}) {
  const threshold = Number(options.threshold) || 128;
  return applyMaskToColor(image, fixedThresholdMask(image, threshold));
}

export function adaptiveThreshold(image, options = {}) {
  const src = grayscale(image);
  const output = blankLike(src);
  const size = oddSize(options.blockSize, 15);
  const c = Number(options.c) || 5;
  const radius = Math.floor(size / 2);
  for (let y = 0; y < src.height; y += 1) {
    for (let x = 0; x < src.width; x += 1) {
      let sum = 0;
      for (let ky = -radius; ky <= radius; ky += 1) {
        for (let kx = -radius; kx <= radius; kx += 1) sum += luminanceAt(src, x + kx, y + ky);
      }
      const threshold = sum / (size * size) - c;
      setGray(output, x, y, luminanceAt(src, x, y) >= threshold ? 255 : 0);
    }
  }
  return applyMaskToColor(image, output);
}

export function otsuThreshold(image) {
  const src = grayscale(image);
  const histogram = new Array(256).fill(0);
  for (let i = 0; i < src.data.length; i += 4) histogram[src.data[i]] += 1;
  const total = src.width * src.height;
  let sum = 0;
  for (let i = 0; i < 256; i += 1) sum += i * histogram[i];
  let sumB = 0;
  let wB = 0;
  let maxVariance = -1;
  let threshold = 0;
  for (let t = 0; t < 256; t += 1) {
    wB += histogram[t];
    if (wB === 0) continue;
    const wF = total - wB;
    if (wF === 0) break;
    sumB += t * histogram[t];
    const mB = sumB / wB;
    const mF = (sum - sumB) / wF;
    const variance = wB * wF * (mB - mF) ** 2;
    if (variance > maxVariance) {
      maxVariance = variance;
      threshold = t;
    }
  }
  return fixedThreshold(image, { threshold });
}

export function dilate(image, options = {}) {
  const threshold = Number(options.threshold) || 128;
  const mask = fixedThresholdMask(image, threshold);
  return applyMaskToColor(image, morphMask(mask, options, "dilate"));
}

export function erode(image, options = {}) {
  const threshold = Number(options.threshold) || 128;
  const mask = fixedThresholdMask(image, threshold);
  return applyMaskToColor(image, morphMask(mask, options, "erode"));
}

export const processors = {
  grayscale,
  meanFilter,
  medianFilter,
  gaussianFilter,
  bilateralFilter,
  adjustBrightnessContrast,
  sharpen,
  histogramEqualization,
  sobel,
  laplacian,
  canny,
  fixedThreshold,
  adaptiveThreshold,
  otsuThreshold,
  dilate,
  erode
};
