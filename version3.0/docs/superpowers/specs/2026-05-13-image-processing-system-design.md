# Image Processing System Design

## Goal

Build a local web application for uploading one image, applying common image processing operations with adjustable parameters, comparing original and processed output side by side, and downloading the processed image.

## Architecture

The system uses Flask for the web server, OpenCV and NumPy for image operations, and a server-rendered HTML interface with Tailwind CDN and vanilla JavaScript. Core image processing is isolated in `app/image_ops.py` so tests can exercise behavior without a browser or Flask request context.

## User Flow

1. User opens the home page.
2. User uploads one image.
3. Browser stores a preview and sends the image plus selected method parameters to `/process`.
4. Server validates input, runs the selected operation, and returns a processed PNG as a data URL with a short method explanation.
5. User compares the original and processed image on the same screen.
6. User downloads the latest processed result.

## Features

The application supports:

- Grayscale conversion.
- Denoising: mean, median, Gaussian, and bilateral filtering.
- Enhancement: brightness, contrast, sharpening, and histogram equalization.
- Edge detection: Sobel, Laplacian, and Canny.
- Segmentation: fixed threshold, adaptive threshold, Otsu threshold, and morphology-assisted thresholding.

Each method exposes only relevant controls. Kernel sizes are normalized to valid odd values where OpenCV requires them. The UI includes concise Chinese method descriptions.

## UI Design

The interface is a professional image lab dashboard. It uses a dark technical palette, compact controls, visible focus states, and stable panels. The first screen is the usable workspace, not a landing page: upload controls, method selection, parameter controls, and side-by-side image previews are all immediately available.

## Error Handling

The backend rejects missing files, unreadable images, unsupported methods, and invalid parameter values with JSON error messages. The frontend shows a concise status message and keeps the original image preview visible.

## Testing

Core processing functions are tested with synthetic NumPy images using `unittest`. Tests cover output shape, grayscale behavior, denoising, enhancement, edge detection, segmentation, method metadata, and validation.

## Deployment

Run with `E:\miniconda3\envs\image\python.exe app.py` from `E:\project-xjtuse\Image processing\version3.0`, then open `http://127.0.0.1:5000`.
