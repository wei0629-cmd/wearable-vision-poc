"""Evaluate difference between a FP32 ONNX model and a QLinearConv (static quant) ONNX model.

This script compares raw ONNX outputs (flattened) across a set of images and reports L2 differences and
relative differences per image, plus runs latency benchmarks.

Usage:
  python scripts/eval_quant_vs_fp32.py --fp32 yolov8n.onnx --qmodel yolov8n.qlinear.real.onnx --images .calib --max 50
"""
import argparse
import os
import time
import numpy as np
import onnxruntime as ort
from PIL import Image


def preprocess_image(path, shape=(1,3,640,640)):
    im = Image.open(path).convert('RGB')
    im = im.resize((shape[3], shape[2]))
    arr = np.array(im).astype(np.float32) / 255.0
    arr = np.transpose(arr, (2, 0, 1))
    arr = np.expand_dims(arr, 0)
    return arr


def run_once(sess, inp_name, x):
    return sess.run(None, {inp_name: x})


def flatten_outputs(outputs):
    return np.concatenate([o.ravel() for o in outputs]) if outputs else np.array([], dtype=np.float32)


def bench_session(sess, inp_name, shape=(1,3,640,640), iters=100, warmup=5):
    x = np.random.rand(*shape).astype(np.float32)
    for _ in range(warmup):
        _ = sess.run(None, {inp_name: x})
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        _ = sess.run(None, {inp_name: x})
        times.append((time.perf_counter()-t0)*1000.0)
    arr = np.array(times)
    return arr.mean(), np.median(arr), np.percentile(arr, 90)


def main(fp32_model, q_model, images_dir, max_images=50):
    s1 = ort.InferenceSession(fp32_model, providers=['CPUExecutionProvider'])
    s2 = ort.InferenceSession(q_model, providers=['CPUExecutionProvider'])
    in1 = s1.get_inputs()[0].name
    in2 = s2.get_inputs()[0].name

    files = [os.path.join(images_dir, f) for f in sorted(os.listdir(images_dir)) if f.lower().endswith(('.jpg','.png','.jpeg'))]
    files = files[:max_images]
    diffs = []
    rels = []

    for p in files:
        x = preprocess_image(p)
        out1 = run_once(s1, in1, x)
        out2 = run_once(s2, in2, x)
        a1 = flatten_outputs([np.asarray(o) for o in out1])
        a2 = flatten_outputs([np.asarray(o) for o in out2])
        # match lengths
        l = min(a1.size, a2.size)
        if l == 0:
            print('skip', p, 'empty outputs')
            continue
        a1 = a1[:l]
        a2 = a2[:l]
        l2 = np.linalg.norm(a1 - a2)
        rel = l2 / (np.linalg.norm(a1) + 1e-8)
        diffs.append(l2)
        rels.append(rel)

    print('Evaluated', len(diffs), 'images')
    if diffs:
        print('L2 mean/median/p90:', np.mean(diffs), np.median(diffs), np.percentile(diffs, 90))
        print('Rel mean/median/p90:', np.mean(rels), np.median(rels), np.percentile(rels, 90))

    # bench
    m1 = bench_session(s1, in1, iters=100, warmup=5)
    m2 = bench_session(s2, in2, iters=100, warmup=5)
    print('\nLatency FP32 mean/median/p90 (ms):', m1)
    print('Latency QLinear mean/median/p90 (ms):', m2)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--fp32', required=True)
    ap.add_argument('--qmodel', required=True)
    ap.add_argument('--images', default='.calib')
    ap.add_argument('--max', type=int, default=50)
    args = ap.parse_args()
    main(args.fp32, args.qmodel, args.images, args.max)
