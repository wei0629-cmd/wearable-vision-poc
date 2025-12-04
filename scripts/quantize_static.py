"""Static quantization helper for ONNX models using onnxruntime.quantization.quantize_static

Generates a QLinearConv-format quantized model suitable for CPU runtime (avoids ConvInteger nodes).

Usage:
  python scripts/quantize_static.py --in yolov8n.inferred.onnx --out yolov8n.qlinear.onnx --calib examples/sample_scene.jpg

If no calibration image is provided the script will use random tensors as calibration samples.
"""
import argparse
import os
from typing import List

import numpy as np

try:
    import cv2
except Exception:
    cv2 = None

from onnxruntime.quantization import quantize_static, QuantFormat, QuantType


class SimpleCalibDataReader:
    """Minimal CalibrationDataReader for onnxruntime.quantization.quantize_static

    It must implement get_next() -> Optional[Dict[input_name, np.array]] and rewind().
    """

    def __init__(self, input_name: str, samples: List[np.ndarray]):
        self.input_name = input_name
        self.samples = samples
        self.idx = 0

    def get_next(self):
        if self.idx >= len(self.samples):
            return None
        arr = self.samples[self.idx]
        self.idx += 1
        return {self.input_name: arr}

    def rewind(self):
        self.idx = 0


def load_image_or_random(path: str, shape=(1, 3, 640, 640)) -> np.ndarray:
    # return a float32 tensor shaped (1,3,H,W) in 0..1 range
    if path and os.path.exists(path) and cv2 is not None:
        im = cv2.imread(path)
        im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
        im = cv2.resize(im, (shape[3], shape[2]))
        arr = im.astype(np.float32) / 255.0
        arr = np.transpose(arr, (2, 0, 1))
        return np.expand_dims(arr, 0).astype(np.float32)
    # fallback: random
    return np.random.rand(*shape).astype(np.float32)


def main(model_in: str, model_out: str, calib_paths: List[str]):
    # open model to get input name/shape
    import onnx

    m = onnx.load(model_in)
    inp = m.graph.input[0]
    input_name = inp.name

    # build calibration samples
    # attempt to determine shape
    # default to (1,3,640,640)
    samples = []
    # prefer provided calib paths
    if calib_paths:
        for p in calib_paths:
            samples.append(load_image_or_random(p))
    # ensure at least 8 samples
    while len(samples) < 8:
        samples.append(load_image_or_random(None))

    dr = SimpleCalibDataReader(input_name, samples)

    quantize_static(
        model_in,
        model_out,
        dr,
        quant_format=QuantFormat.QOperator,
        per_channel=True,
        activation_type=QuantType.QUInt8,
        weight_type=QuantType.QInt8,
    )


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='infile', required=True)
    ap.add_argument('--out', dest='outfile', required=True)
    ap.add_argument('--calib', dest='calib', nargs='*', default=[]) 
    args = ap.parse_args()
    main(args.infile, args.outfile, args.calib)
