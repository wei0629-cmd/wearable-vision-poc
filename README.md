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
- `.venv` and large model files are ignored via `.gitignore`  do not commit virtualenv or large artifacts.
- If you run into push/rebase conflicts during publishing, resolve merge conflicts and run `git rebase --continue`.

Testing

```powershell
pip install pytest
pytest -q
```

Next steps
- Improve robustness for on-device inference, add model download/release artifacts, and provide prebuilt ONNX assets via GitHub Releases.

---

This README preserves both English and Chinese documentation in a single file.
