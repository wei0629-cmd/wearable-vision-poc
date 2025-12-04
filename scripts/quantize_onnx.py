"""
Quantize an ONNX model (dynamic quantization) using onnxruntime.quantization.quantize_dynamic if available.

Usage:
    python scripts/quantize_onnx.py --in yolov8n.onnx --out yolov8n.quant.onnx

Notes:
- Dynamic quantization is fast and doesn't require calibration datasets.
- For best INT8 accuracy you'd use static quantization with a calibration dataset (not implemented here by default).
"""
import argparse
import os


def quantize_dynamic_model(infile: str, outfile: str, weight_type: str = 'QInt8'):
    try:
        from onnxruntime.quantization import quantize_dynamic, QuantType
    except Exception as e:
        raise RuntimeError('onnxruntime.quantization is not available. Install onnxruntime-tools / onnxruntime to enable quantization') from e

    if not os.path.exists(infile):
        raise FileNotFoundError(infile)

    qtype = QuantType.QInt8 if weight_type.lower() == 'qint8' else QuantType.QUInt8
    # call quantize_dynamic with the detected weight type
    # (avoid passing unknown kwargs like optimize_model which may not be supported
    # by the installed onnxruntime-tools version)
    quantize_dynamic(infile, outfile, weight_type=qtype)
    return outfile


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='infile', required=True)
    ap.add_argument('--out', dest='outfile', required=True)
    ap.add_argument('--weight_type', default='QInt8', help='QInt8 or QUInt8')
    args = ap.parse_args()
    out = quantize_dynamic_model(args.infile, args.outfile, args.weight_type)
    print('Quantized model saved to', out)
