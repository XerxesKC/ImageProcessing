import assert from "node:assert/strict";
import {
  grayscale,
  meanFilter,
  medianFilter,
  gaussianFilter,
  bilateralFilter,
  adjustBrightnessContrast,
  sharpen,
  histogramEqualization,
  otsuThreshold,
  fixedThreshold,
  dilate,
  erode
} from "../src/imageProcessing.js";

function image(width, height, values) {
  return { width, height, data: new Uint8ClampedArray(values) };
}

function rgba(gray) {
  return [gray, gray, gray, 255];
}

function grayAt(result, x, y) {
  const i = (y * result.width + x) * 4;
  return result.data[i];
}

function pixelAt(result, x, y) {
  const i = (y * result.width + x) * 4;
  return Array.from(result.data.slice(i, i + 4));
}

function test(name, fn) {
  try {
    fn();
    console.log(`ok - ${name}`);
  } catch (error) {
    console.error(`not ok - ${name}`);
    throw error;
  }
}

test("grayscale converts RGB using luminance weights", () => {
  const src = image(1, 1, [255, 0, 0, 255]);
  const result = grayscale(src);
  assert.equal(result.data[0], 76);
  assert.equal(result.data[1], 76);
  assert.equal(result.data[2], 76);
  assert.equal(result.data[3], 255);
});

test("meanFilter averages a 3x3 neighborhood", () => {
  const pixels = [
    ...rgba(0), ...rgba(0), ...rgba(0),
    ...rgba(0), ...rgba(90), ...rgba(0),
    ...rgba(0), ...rgba(0), ...rgba(0)
  ];
  const result = meanFilter(image(3, 3, pixels), { size: 3 });
  assert.equal(grayAt(result, 1, 1), 10);
});

test("color-preserving denoise filters process RGB channels independently", () => {
  const pixels = [
    0, 0, 0, 255, 0, 0, 0, 255, 0, 0, 0, 255,
    0, 0, 0, 255, 90, 180, 45, 255, 0, 0, 0, 255,
    0, 0, 0, 255, 0, 0, 0, 255, 0, 0, 0, 255
  ];
  const src = image(3, 3, pixels);
  assert.deepEqual(pixelAt(meanFilter(src, { size: 3 }), 1, 1), [10, 20, 5, 255]);
  assert.deepEqual(pixelAt(medianFilter(src, { size: 3 }), 1, 1), [0, 0, 0, 255]);

  const gaussianPixel = pixelAt(gaussianFilter(src, { size: 3, sigma: 1 }), 1, 1);
  assert.notEqual(gaussianPixel[0], gaussianPixel[1]);
  assert.notEqual(gaussianPixel[1], gaussianPixel[2]);

  const bilateralPixel = pixelAt(bilateralFilter(src, { size: 3, sigmaSpace: 3, sigmaRange: 35 }), 1, 1);
  assert.notEqual(bilateralPixel[0], bilateralPixel[1]);
  assert.notEqual(bilateralPixel[1], bilateralPixel[2]);
});

test("sharpen preserves color instead of converting to grayscale", () => {
  const src = image(3, 3, [
    10, 20, 30, 255, 10, 20, 30, 255, 10, 20, 30, 255,
    10, 20, 30, 255, 30, 80, 140, 255, 10, 20, 30, 255,
    10, 20, 30, 255, 10, 20, 30, 255, 10, 20, 30, 255
  ]);
  const result = sharpen(src, { amount: 0.2 });
  assert.notEqual(pixelAt(result, 1, 1)[0], pixelAt(result, 1, 1)[1]);
});

test("histogramEqualization enhances luminance without forcing grayscale", () => {
  const src = image(2, 1, [20, 40, 80, 255, 80, 120, 180, 255]);
  const result = histogramEqualization(src);
  assert.notEqual(pixelAt(result, 1, 0)[0], pixelAt(result, 1, 0)[1]);
});

test("histogramEqualization amount blends original and equalized luminance", () => {
  const src = image(2, 1, [20, 40, 80, 255, 80, 120, 180, 255]);
  const unchanged = histogramEqualization(src, { amount: 0 });
  assert.deepEqual(pixelAt(unchanged, 1, 0), [80, 120, 180, 255]);
});

test("adjustBrightnessContrast clamps channel output", () => {
  const src = image(1, 1, [250, 10, 100, 255]);
  const result = adjustBrightnessContrast(src, { brightness: 20, contrast: 2 });
  assert.deepEqual(Array.from(result.data), [255, 30, 120, 255]);
});

test("adjustBrightnessContrast changes contrast around image mean", () => {
  const src = image(3, 1, [
    160, 160, 160, 255,
    192, 192, 192, 255,
    224, 224, 224, 255
  ]);
  const result = adjustBrightnessContrast(src, { brightness: 0, contrast: 2 });
  assert.deepEqual(pixelAt(result, 0, 0), [128, 128, 128, 255]);
  assert.deepEqual(pixelAt(result, 1, 0), [192, 192, 192, 255]);
  assert.deepEqual(pixelAt(result, 2, 0), [255, 255, 255, 255]);
});

test("fixedThreshold keeps original foreground colors and masks background", () => {
  const src = image(2, 1, [20, 30, 40, 255, 180, 70, 40, 255]);
  const result = fixedThreshold(src, { threshold: 90 });
  assert.deepEqual(pixelAt(result, 0, 0), [0, 0, 0, 255]);
  assert.deepEqual(pixelAt(result, 1, 0), [180, 70, 40, 255]);
});

test("otsuThreshold separates a bimodal image and preserves foreground color", () => {
  const src = image(4, 1, [
    10, 8, 12, 255,
    12, 10, 14, 255,
    220, 80, 40, 255,
    230, 90, 50, 255
  ]);
  const result = otsuThreshold(src);
  assert.equal(grayAt(result, 0, 0), 0);
  assert.deepEqual(pixelAt(result, 3, 0), [230, 90, 50, 255]);
});

test("dilate and erode keep color result semantics for binary images", () => {
  const cross = image(3, 3, [
    ...rgba(0), ...rgba(255), ...rgba(0),
    ...rgba(255), ...rgba(255), ...rgba(255),
    ...rgba(0), ...rgba(255), ...rgba(0)
  ]);
  const dilated = dilate(cross, { size: 3 });
  assert.equal(grayAt(dilated, 1, 1), 255);
  assert.equal(grayAt(dilated, 0, 0), 0);

  const eroded = erode(image(3, 3, [
    ...rgba(255), ...rgba(255), ...rgba(255),
    ...rgba(255), ...rgba(255), ...rgba(255),
    ...rgba(255), ...rgba(255), ...rgba(255)
  ]), { size: 3 });
  assert.equal(grayAt(eroded, 1, 1), 255);
  assert.equal(grayAt(eroded, 0, 0), 0);
});

test("dilate and erode apply morphology masks back to original colors", () => {
  const src = image(3, 3, [
    20, 60, 200, 255, 20, 70, 180, 255, 20, 60, 200, 255,
    20, 60, 200, 255, 250, 160, 120, 255, 20, 60, 200, 255,
    20, 60, 200, 255, 20, 70, 180, 255, 20, 60, 200, 255
  ]);
  const dilated = dilate(src, { size: 3, threshold: 120 });
  assert.deepEqual(pixelAt(dilated, 0, 0), [20, 60, 200, 255]);

  const eroded = erode(src, { size: 3, threshold: 120 });
  assert.deepEqual(pixelAt(eroded, 1, 1), [0, 0, 0, 255]);
});
