"""
Lightweight detection wrapper using ultralytics YOLO
Provides functions to run detection on images and return structured results.
"""
from typing import List, Dict, Any
import numpy as np
from PIL import Image

try:
    from ultralytics import YOLO
    _HAS_YOLO = True
except Exception:
    _HAS_YOLO = False


class Detector:
    def __init__(self, model: str = 'yolov8n.pt', load_model: bool = True):
        """Initialize detector. By default uses yolov8n (nano) model name if available.
        You can provide a path to a custom model file.
        """
        self.model_name = model
        # allow lazy loading of heavy weights to avoid network/download in tests
        self.model = None
        if _HAS_YOLO and load_model:
            try:
                self.model = YOLO(model)
            except Exception:
                # if loading fails (network/offline), keep model None and let predict return empty
                self.model = None

    def load_weights(self, model: str = None):
        """Load model weights after construction. Useful for tests or deferred initialization."""
        if not _HAS_YOLO:
            raise RuntimeError('ultralytics YOLO not available in environment')
        if model is not None:
            self.model_name = model
        self.model = YOLO(self.model_name)

    def predict(self, image: np.ndarray, conf_thresh: float = 0.3) -> List[Dict[str, Any]]:
        """Run detection on a numpy image (BGR or RGB). Returns list of {label, conf, bbox}
        bbox = (x_min, y_min, x_max, y_max)
        """
        if self.model is None:
            # fallback: return empty
            return []

        # ultralytics accepts PIL or numpy
        img = Image.fromarray(image.astype('uint8'))
        results = self.model(img, conf=conf_thresh, verbose=False)
        detections = []
        # results is a list of Results (for each image) — we just used 1 image
        if len(results) == 0:
            return []
        res = results[0]
        boxes = res.boxes
        for box in boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            xyxy = box.xyxy[0].tolist()  # x1,y1,x2,y2
            label = res.names.get(cls, str(cls)) if hasattr(res, 'names') else str(cls)
            detections.append({'label': label, 'conf': round(conf, 3), 'bbox': [round(x, 1) for x in xyxy]})
        return detections


if __name__ == '__main__':
    import cv2
    import sys
    img_path = sys.argv[1] if len(sys.argv) > 1 else 'examples/sample_scene.jpg'
    img = cv2.cvtColor(cv2.imread(img_path), cv2.COLOR_BGR2RGB)
    d = Detector()
    print(d.predict(img))
