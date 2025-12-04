import os
import subprocess
import sys


def test_export_model_skip_if_missing_ultralytics():
    # Skip if ultralytics not available
    try:
        import ultralytics  # noqa: F401
    except Exception:
        print('Skipping export test: ultralytics not installed')
        return
    # prefer local weights if present
    weights = 'yolov8n.pt'
    if not os.path.exists(weights):
        print('Skipping export test: weights not found')
        return
    out = 'build_test_yolov8n.onnx'
    subprocess.check_call([sys.executable, 'scripts/export_model.py', '--weights', weights, '--out', out, '--overwrite'])
    assert os.path.exists(out)
    # cleanup
    os.remove(out)


def test_quantize_skip_if_onnxruntime_missing():
    try:
        import onnxruntime  # noqa: F401
        from onnxruntime.quantization import quantize_dynamic  # noqa: F401
    except Exception:
        print('Skipping quantize test: onnxruntime.quantization missing')
        return
    # need an existing small ONNX - create a dummy file or skip
    dummy = 'dummy.onnx'
    if not os.path.exists(dummy):
        print('Skipping quantize test: no dummy.onnx present')
        return
    out = 'dummy.quant.onnx'
    subprocess.check_call([sys.executable, 'scripts/quantize_onnx.py', '--in', dummy, '--out', out])
    assert os.path.exists(out)
    os.remove(out)
