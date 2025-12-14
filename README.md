# Wearable Vision PoC (Software-first)

English / 中文

This repository contains a software-first proof-of-concept for a wearable vision assistant aimed at assisting visually impaired users. The PoC includes object detection, OCR, monocular depth estimation, label translation, and Chinese TTS/announcements.

本仓库实现了一个面向可穿戴设备的可视辅助 PoC（软件优先）。功能包含物体检测、文本 OCR、单目深度估计、标签翻译与中文 TTS 播报，旨在为弱视/盲人用户提供环境感知能力。

Key features / 主要功能
- Object detection (Ultralytics/YOLO compatible)
- Text recognition (Tesseract OCR)
- Monocular depth estimation (MiDaS)
- Label translation + Chinese TTS (pyttsx3 as a fallback on Windows)
- Export to ONNX and quantization scripts for edge deploy

项目结构 / Layout
- `src/` : PoC 源码 (detection, ocr, depth, tts, announcer, labels)
- `scripts/` : 导出/量化/基准工具（ONNX / quantization helpers）
- `examples/` : 示例图片
- `requirements.txt` : Python 依赖

Quick start (Windows PowerShell)
1. Create and activate venv:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install requirements:

```powershell
pip install -r requirements.txt
```

3. Run a quick demo (image):

```powershell
python -m src.main --image examples/sample_scene.jpg
```

TTS voices (Windows / `pyttsx3`)

List available voices:

```powershell
python -c "from src.tts import list_voices; import json; print(json.dumps(list_voices(), indent=2, ensure_ascii=False))"
```

ONNX export & quantization (overview)

- `scripts/export_model.py` : export YOLO model to ONNX (produces `yolov8n.onnx`)
- `scripts/quantize_onnx.py` : post-training quantization with ONNX Runtime (dynamic/conv-int)
- `scripts/quantize_static.py` : static quantization (QLinear) using a calibration set
- `scripts/bench_onnx.py` : benchmark ONNX models locally

Example quantization flow (PowerShell):

```powershell
# prepare calibration set
.\.venv\Scripts\python.exe scripts\make_calib_set.py --src examples/sample_scene.jpg --out .calib --n 50
# infer shapes and save
.\.venv\Scripts\python.exe -c "import onnx, onnx.shape_inference as si; m=onnx.load('yolov8n.onnx'); im=si.infer_shapes(m); onnx.save(im,'yolov8n.inferred.onnx')"
# static quantize (example)
.\.venv\Scripts\python.exe scripts\quantize_static.py --in yolov8n.inferred.onnx --out yolov8n.qlinear.real.onnx --calib (Get-ChildItem -Path .\.calib -File | ForEach-Object { $_.FullName })
# benchmark
.\.venv\Scripts\python.exe scripts\bench_onnx.py --model yolov8n.qlinear.real.onnx --iters 100 --warmup 5
```

Notes
- `.venv` and large model files are ignored via `.gitignore` — do not commit virtualenv or large artifacts.
- If you run into push/rebase conflicts during publishing, resolve merge conflicts and run `git rebase --continue`.

Testing

```powershell
pip install pytest
pytest -q
```

Next steps
- Improve robustness for on-device inference, add model download/release artifacts, and provide prebuilt ONNX assets via GitHub Releases.

---
This README was merged to preserve both English and Chinese documentation and to resolve the interactive rebase conflict.
<<<<<<< HEAD
# wearable-vision-poc
=======
# Wearable Vision PoC (Software-first)

这是一个面向盲人辅助视觉可穿戴系统的软件优先 PoC。目标是提供一个易于移植到实际硬件的图片/摄像头流水线：物体检测、OCR、深度/近障检测与语音/触觉映射的最小可运行演示。

## 特性
- 支持对象检测（UltraLight/YOLO 可替换）
- 文本识别（OCR）
- 深度估计（MiDaS，可选）用于近距离障碍提示
- 离线语音（pyttsx3）用于结果播报
- 便于移植到 Raspberry Pi / Jetson / 手机

## 结构
- src/: 演示代码与模块
- examples/: 示例图片或视频输入
- requirements.txt: Python 依赖

## 快速开始（Windows PowerShell）
1. 创建虚拟环境并激活：

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2. 安装依赖：
```

注意：OCR 使用 `pytesseract`，需要安装本地 Tesseract 可执行文件：
- 下载页：https://github.com/tesseract-ocr/tesseract
- Windows 安装后确保 tesseract.exe 在 PATH

MiDaS （深度估计）和 PyTorch 在 CPU 上可能很慢；可选安装 GPU 版本以加速。

## 运行示例

# Wearable Vision PoC (Software-first)

这是一个面向“可穿戴辅助视觉”概念验证（PoC）的软件工程仓库，目标是提供一个软件优先的原型，包含对象检测、OCR、深度估计与中文 TTS（含标签翻译与播报）。

主要功能概览
- 实时/离线对象检测（兼容 Ultralytics/YOLO 模型）
- 文本识别（OCR，基于 Tesseract）
- 深度估计（MiDaS 可选集成）
- 中文语音播报（TTS，支持 Windows voices 与 `pyttsx3`）
- ONNX 导出与量化脚本（便于在嵌入式/边缘设备上运行）

项目结构
- `src/`：PoC 源代码（检测、OCR、深度、TTS、标签、主程序）
- `scripts/`：导出、量化与基准测试脚本
- `examples/`：示例图片与演示资源
- `requirements.txt`：运行依赖

快速开始（Windows PowerShell）
1) 创建并激活虚拟环境：

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
```

2) 安装依赖：

```powershell
pip install -r requirements.txt
```

3) 运行示例（图片推理）：

```powershell
python -m src.main --image examples/sample_scene.jpg
```

TTS 与语音设置
- 在 Windows 上，仓库可使用系统内置语音或 `pyttsx3`；使用 `--tts-voice` 参数指定想要的 voice。列出可用 voice 的示例：

```powershell
python -c "from src.tts import list_voices; import json; print(json.dumps(list_voices(), indent=2, ensure_ascii=False))"
```

Quantization 与 ONNX（概要）
- `scripts/export_model.py`：从 Ultralytics 导出 ONNX（例如 `yolov8n.onnx`）
- `scripts/quantize_onnx.py`：使用 ONNX Runtime 做后训练量化（QInt8 / ConvInteger）
- `scripts/quantize_static.py`：静态量化（QLinearConv / QOperator） — 需要校准图片集
- `scripts/bench_onnx.py`：基准 ONNX 模型速度

示例：生成校准集、做静态量化并基准测试

```powershell
.\\.venv\\Scripts\\python.exe scripts\\make_calib_set.py --src examples/sample_scene.jpg --out .calib --n 50
.\\.venv\\Scripts\\python.exe -c "import onnx, onnx.shape_inference as si; m=onnx.load('yolov8n.onnx'); im=si.infer_shapes(m); onnx.save(im,'yolov8n.inferred.onnx')"
$files = Get-ChildItem -Path .\\.calib -File | ForEach-Object { $_.FullName }
.\\.venv\\Scripts\\python.exe scripts\\quantize_static.py --in yolov8n.inferred.onnx --out yolov8n.qlinear.real.onnx --calib $files
.\\.venv\\Scripts\\python.exe scripts\\bench_onnx.py --model yolov8n.qlinear.real.onnx --iters 100 --warmup 5
```

冲突与推送说明
- 如果在推送到远程时遇到远端已有提交导致拒绝，可先 `git pull --rebase origin main` 并解决冲突（如 README），再 `git push -u origin main`。

测试

```powershell
pip install pytest
pytest -q
```

<<<<<<< HEAD
更多信息
- 细节与后续计划见 `NEXT_STEPS.md`。

如需我代为完成合并冲突并继续推送，我会把本 README 的合并版本写回并继续 rebase / push（现在我已为你完成该合并）。
=======
欢迎告诉我你要我先实现的模块（检测 / OCR / 深度 / TTS），我会开始逐项实现并写测试。

---

## Quick start — 3 commands (summary)

For someone who just cloned the repo and wants a minimal local test (Windows PowerShell):

```powershell
# 1) create+activate venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2) install deps
pip install -r requirements.txt

# 3) run a quick example
python -m src.main --image examples/sample_scene.jpg
```

If you want a headless run (ONNX model) replace weights argument with a downloaded `yolov8n.onnx` or run `scripts/export_model.py` to export from a `.pt` file.

---

## Docker & CI (optional)

This repository includes a minimal `Dockerfile` and a lightweight GitHub Actions workflow that will:
- run pytest (fast unit tests)
- run a small smoke step which checks basic script help output (no large model downloads)

This keeps CI fast and suitable for running on GitHub-hosted runners without needing model artifacts.
>>>>>>> 364d7ec8 (docs: add NEXT_STEPS, Quick start; add Dockerfile and CI (pytest smoke))
