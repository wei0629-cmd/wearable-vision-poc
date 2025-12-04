"""
Minimal pipeline runner for the PoC — takes an image, runs detection, OCR, optional depth,
and synthesizes a short spoken summary and tactile mapping (printed simulation). 

Usage example:
python -m src.main --image examples/sample_scene.jpg
"""
import argparse
import cv2
import numpy as np
from .detection import Detector
from .labels import translate as translate_label_cn
from .ocr import read_text_from_image
import shutil
from .depth import DepthEstimator
from .tts import speak


def tactile_map_from_detections(detections, image_shape):
    """Simple simulation: for each detection, assign left/center/right and produce a vibration pattern.
    Return list of (label, position, vibration_strength)
    position in {left, center, right}
    strength: 0..1
    """
    width = image_shape[1]
    mapped = []
    for d in detections:
        x1, _, x2, _ = d['bbox']
        cx = (x1 + x2) / 2.0
        frac = cx / width
        if frac < 0.33:
            pos = 'left'
        elif frac < 0.66:
            pos = 'center'
        else:
            pos = 'right'
        # strength inversely proportional to bbox area (bigger object -> closer?)
        x1, y1, x2, y2 = d['bbox']
        area = max(1.0, (x2 - x1) * (y2 - y1))
        strength = min(1.0, 1.0 / (area / (width * image_shape[0]) + 0.001))
        mapped.append({'label': d['label'], 'position': pos, 'strength': round(float(strength), 2), 'conf': d['conf']})
    return mapped


def _translate_label(label: str) -> str:
    # small mapping for common classes to Chinese
    mapping = {
        'person': '人',
        'bicycle': '自行车',
        'car': '车',
        'motorbike': '摩托车',
        'bus': '公交车',
        'truck': '卡车',
        'dog': '狗',
        'cat': '猫',
        'bottle': '瓶子',
        'cup': '杯子',
        'chair': '椅子',
        'phone': '手机',
        'wallet': '钱包'
    }
    return mapping.get(label.lower(), label)


def summarize_and_speak(detections, ocr_text, depth_map):
    # choose language from TTS engine
    try:
        from .tts import get_current_language
        lang = get_current_language()
    except Exception:
        lang = 'en'

    summary_parts = []
    if len(detections) > 0:
        top = detections[:3]
        if lang.startswith('zh'):
            names = ', '.join([f"{translate_label_cn(d['label'])}（{int(d['conf']*100)}%）" for d in top])
            summary_parts.append('检测到：' + names)
        else:
            names = ', '.join([f"{d['label']} ({d['conf']})" for d in top])
            summary_parts.append('Detected: ' + names)

    if ocr_text:
        if lang.startswith('zh'):
            summary_parts.append('检测到文本：' + (ocr_text[:100] + '...' if len(ocr_text) > 100 else ocr_text))
        else:
            summary_parts.append('Text spotted: ' + (ocr_text[:100] + '...' if len(ocr_text) > 100 else ocr_text))

    if depth_map is not None:
        near_ratio = (depth_map < 0.25).mean()
        if near_ratio > 0.01:
            if lang.startswith('zh'):
                summary_parts.append('附近有近距离障碍 — 请小心')
            else:
                summary_parts.append('Close obstacle(s) nearby — be cautious')

    if len(summary_parts) > 0:
        full = '。'.join(summary_parts) if lang.startswith('zh') else '. '.join(summary_parts)
    else:
        full = '未检测到显著目标。' if lang.startswith('zh') else 'No notable items detected.'

    print('[SPEAK]', full)
    speak(full)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--image', type=str, help='Path to input image')
    ap.add_argument('--use-depth', action='store_true', help='Enable MiDaS depth estimation (slow)')
    ap.add_argument('--tts-voice', type=str, default=None, help='Optional TTS voice substring or language e.g. "zh" or "Microsoft Huihui"')
    ap.add_argument('--conf', type=float, default=0.3, help='Detection confidence threshold')
    ap.add_argument('--min-conf', type=float, default=0.3, help='Minimum confidence to announce (min_conf)')
    ap.add_argument('--debounce', type=float, default=3.0, help='Debounce time (seconds) to avoid repeated announcements')
    args = ap.parse_args()

    img = cv2.imread(args.image)
    if img is None:
        raise SystemExit('Failed to load image: ' + str(args.image))
    # unify to RGB
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # initialize TTS voice: prefer Chinese by default if available
    try:
        from .tts import init_tts, list_voices
        if args.tts_voice:
            init_tts(args.tts_voice)
        else:
            # pick Chinese if available
            voices = list_voices()
            has_zh = any('zh' in v.get('languages', '').lower() or 'chinese' in v.get('name', '').lower() for v in voices)
            if has_zh:
                init_tts('zh')
    except Exception:
        # ignore TTS init failures for demo
        pass

    # detector
    det = Detector()
    detections = det.predict(rgb, conf_thresh=args.conf)
    print('Detections:', detections)

    # run OCR only if system Tesseract is available
    if shutil.which('tesseract') is not None:
        ocr = read_text_from_image(rgb)
    else:
        ocr = {'text': '', 'boxes': []}
        print('OCR skipped: tesseract executable not found in PATH')
    print('OCR text:', ocr.get('text', '')[:200])

    depth_map = None
    if args.use_depth:
        de = DepthEstimator()
        depth_map = de.predict(rgb)
        print('Depth map shape', depth_map.shape)

    # apply announcement filtering and tactile map simulation
    from .announcer import Announcer
    announcer = Announcer(min_conf=args.min_conf, debounce_s=args.debounce)
    # filter detections that should be announced (affects tactile map too)
    filtered = []
    now = None
    for d in detections:
        if announcer.should_announce(d['label'], d['bbox'], d['conf'], now=now):
            filtered.append(d)

    tactile = tactile_map_from_detections(filtered, rgb.shape)
    print('Tactile map (sim):', tactile)

    summarize_and_speak(filtered, ocr.get('text', ''), depth_map)


if __name__ == '__main__':
    main()
