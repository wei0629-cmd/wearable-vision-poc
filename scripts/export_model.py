"""
Export a YOLO model to ONNX format (uses ultralytics YOLO API if available).

Usage:
    python scripts/export_model.py --weights yolov8n.pt --out yolov8n.onnx --opset 12

This script will prefer a local weights path. If weights are not present it will let ultralytics download when possible.
"""
import argparse
import os


def export_model(weights: str, out: str, opset: int = 12, format: str = 'onnx', overwrite: bool = False):
    try:
        from ultralytics import YOLO
    except Exception as e:
        raise RuntimeError('ultralytics package not available; please install it to export models') from e

    if os.path.exists(out) and not overwrite:
        print(f'Output already exists: {out} (use --overwrite to replace)')
        return out

    model = YOLO(weights)
    print('Exporting model… this may take a while')
    # ultralytics .export API will save file to cwd by default or return bytes
    model.export(format=format, opset=opset, imgsz=640)
    # exported filename usually derived from model/name, check cwd
    expected = os.path.basename(weights).replace('.pt', f'.{format}')
    if os.path.exists(expected):
        os.rename(expected, out)
        print('Saved to', out)
        return out
    # fall back: check if out exists
    if os.path.exists(out):
        print('Saved to', out)
        return out
    raise RuntimeError('Failed to find exported file in current directory')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--weights', default='yolov8n.pt')
    ap.add_argument('--out', default='yolov8n.onnx')
    ap.add_argument('--opset', type=int, default=12)
    ap.add_argument('--format', default='onnx')
    ap.add_argument('--overwrite', action='store_true')
    args = ap.parse_args()
    res = export_model(args.weights, args.out, args.opset, args.format, args.overwrite)
    print('Export complete:', res)
