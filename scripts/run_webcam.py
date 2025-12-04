"""
Run webcam demo: live detection -> tactile simulation printouts + optional TTS speak of top results.
Press 'q' to quit.
"""
import cv2
import argparse
from src.detection import Detector
from src.tts import speak


def tactile_map_from_bbox_list(detections, frame_shape):
    width = frame_shape[1]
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
        mapped.append({'label': d['label'], 'pos': pos, 'conf': d['conf']})
    return mapped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--conf', type=float, default=0.35)
    ap.add_argument('--speak', action='store_true')
    ap.add_argument('--tts-voice', type=str, default=None, help='Optional TTS voice substring or language e.g. "zh"')
    ap.add_argument('--camera', type=int, default=0)
    args = ap.parse_args()

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise SystemExit('Failed to open camera')

    # initialize TTS voice: prefer Chinese by default if available
    try:
        from src.tts import init_tts, list_voices
        if args.tts_voice:
            init_tts(args.tts_voice)
        else:
            voices = list_voices()
            has_zh = any('zh' in v.get('languages', '').lower() or 'chinese' in v.get('name','').lower() for v in voices)
            if has_zh:
                init_tts('zh')
    except Exception:
        pass

    det = Detector()
    # announcer for live demo
    from src.announcer import Announcer
    announcer = Announcer(min_conf=args.conf, debounce_s=2.5)
    print('Webcam demo running — press q to exit')

    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        dets = det.predict(rgb, conf_thresh=args.conf)
        if len(dets) > 0:
            mapped = tactile_map_from_bbox_list(dets, frame.shape)
            for m in mapped:
                print('Detected', m)
            if args.speak:
                top = dets[0]
                # skip speaking if announcer says not to
                if not announcer.should_announce(top['label'], top['bbox'], top['conf']):
                    continue
                    # speak in Chinese if available
                    try:
                        from src.tts import get_current_language
                        lang = get_current_language()
                    except Exception:
                        lang = 'en'
                    if lang.startswith('zh'):
                        label_txt = top['label']
                        # simple mapping
                        # use labels_cn translation if available
                        try:
                            from src.labels import translate as translate_label_cn
                            label_display = translate_label_cn(label_txt)
                        except Exception:
                            mapping = {'person': '人', 'cup': '杯子', 'bottle': '瓶子'}
                            label_display = mapping.get(label_txt.lower(), label_txt)
                        speak(f"检测到 {label_display}，置信度 {int(top['conf']*100)}%")
                    else:
                        speak(f"Detected {top['label']}, confidence {int(top['conf']*100)} percent")

        cv2.imshow('wearable-vision webcam (press q to stop)', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
