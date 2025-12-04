"""Simple ONNX Runtime CPU benchmark helper

Usage:
  python scripts/bench_onnx.py --model yolov8n.onnx --iters 200 --warmup 10

The script runs warmup inferences then measures latency across `iters` runs
and prints basic statistics (mean/ms, median/ms, fps).
"""
import time
import argparse
import numpy as np
import onnxruntime as ort


def run_benchmark(model_path: str, iters: int = 200, warmup: int = 10):
    sess = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"]) 
    # inspect input shape - typical YOLO is (1,3,640,640)
    inp = sess.get_inputs()[0]
    shape = [dim if isinstance(dim, int) else 1 for dim in inp.shape]  # replace dynamic dims with 1
    # use default 640 if unspecified
    if len(shape) >= 4 and shape[2] == 1 and shape[3] == 1:
        shape[2] = 640
        shape[3] = 640

    input_shape = tuple([1, 3, shape[2], shape[3]])
    x = np.random.rand(*input_shape).astype(np.float32)

    # warmup
    for _ in range(warmup):
        _ = sess.run(None, {inp.name: x})

    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        _ = sess.run(None, {inp.name: x})
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000.0)

    arr = np.array(times)
    mean = arr.mean()
    median = np.median(arr)
    p90 = np.percentile(arr, 90)
    fps = 1000.0 / mean if mean > 0 else float('inf')

    print(f"Model: {model_path}")
    print(f"Input shape: {input_shape}")
    print(f"Runs: {iters}  warmup: {warmup}")
    print(f"Mean latency: {mean:.2f} ms | Median: {median:.2f} ms | P90: {p90:.2f} ms | FPS: {fps:.2f}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    ap.add_argument('--iters', type=int, default=200)
    ap.add_argument('--warmup', type=int, default=10)
    args = ap.parse_args()
    run_benchmark(args.model, args.iters, args.warmup)
