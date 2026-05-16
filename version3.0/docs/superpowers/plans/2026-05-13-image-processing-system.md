# Image Processing System Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a complete local web image processing system with upload, parameterized processing, preview comparison, method explanations, and download.

**Architecture:** Flask serves a single-page interface and JSON/image APIs. OpenCV processing lives in a focused module that accepts NumPy arrays and dictionaries of parameters. Vanilla JavaScript handles upload previews, method-specific controls, API calls, status messages, and downloads.

**Tech Stack:** Python 3.10, Flask, OpenCV, NumPy, unittest, Tailwind CDN, vanilla JavaScript.

---

### File Structure

- `app.py`: Flask entrypoint and HTTP routes.
- `app/__init__.py`: Package marker.
- `app/image_ops.py`: Core OpenCV operations and method metadata.
- `templates/index.html`: Main web interface.
- `static/css/styles.css`: UI polish beyond Tailwind utilities.
- `static/js/main.js`: Browser upload, controls, processing, and download behavior.
- `tests/test_image_ops.py`: Unit tests for processing behavior.
- `requirements.txt`: Runtime dependencies already present in the provided Conda environment.
- `README.md`: Setup and run instructions.

### Task 1: Core Image Operations

**Files:**
- Create: `tests/test_image_ops.py`
- Create: `app/__init__.py`
- Create: `app/image_ops.py`

- [x] **Step 1: Write failing tests**

Tests import `app.image_ops`, create synthetic images, and assert behavior for grayscale, filtering, enhancement, edges, segmentation, metadata, and invalid methods.

- [x] **Step 2: Run tests and verify failure**

Run: `E:\miniconda3\envs\image\python.exe -m unittest discover -s tests -v`
Expected: FAIL because `app.image_ops` does not exist yet.

- [ ] **Step 3: Implement image operations**

Create `process_image(image, method, params)` and `METHOD_INFO`. Normalize numeric parameters and return BGR images suitable for PNG encoding.

- [ ] **Step 4: Run tests and verify pass**

Run: `E:\miniconda3\envs\image\python.exe -m unittest discover -s tests -v`
Expected: all tests pass.

### Task 2: Flask API

**Files:**
- Create: `app.py`

- [ ] **Step 1: Implement routes**

Add `/`, `/methods`, and `/process`. Decode uploads with OpenCV, call `process_image`, encode PNG, and return JSON.

- [ ] **Step 2: Smoke test import**

Run: `E:\miniconda3\envs\image\python.exe -m py_compile app.py app/image_ops.py`
Expected: exit code 0.

### Task 3: Frontend Interface

**Files:**
- Create: `templates/index.html`
- Create: `static/css/styles.css`
- Create: `static/js/main.js`

- [ ] **Step 1: Build UI**

Create a dashboard workspace with upload, method groups, dynamic parameter controls, side-by-side previews, explanation text, and download button.

- [ ] **Step 2: Verify static references**

Run: `E:\miniconda3\envs\image\python.exe -m py_compile app.py app/image_ops.py`
Expected: exit code 0.

### Task 4: Documentation and Target Copy

**Files:**
- Create: `README.md`
- Create: `requirements.txt`
- Copy project to `E:\project-xjtuse\Image processing\version3.0`

- [ ] **Step 1: Write run instructions**

Document the exact Conda Python command and browser URL.

- [ ] **Step 2: Verify target project**

Run unit tests from the E drive target directory.
Expected: all tests pass.
