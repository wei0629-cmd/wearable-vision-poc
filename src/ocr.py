"""
OCR helper using pytesseract. Returns detected text and optional bounding boxes.
"""
from typing import Dict, Any, List
import pytesseract
from PIL import Image
import numpy as np

pytesseract.pytesseract.tesseract_cmd = pytesseract.pytesseract.tesseract_cmd  # keep default


def read_text_from_image(image: np.ndarray) -> Dict[str, Any]:
    """image: numpy array (RGB or grayscale). Returns dict with 'text' and 'boxes'
    boxes: list of {text, bbox}
    """
    pil = Image.fromarray(image.astype('uint8'))
    # full text
    text = pytesseract.image_to_string(pil)

    # detailed boxes
    boxes_raw = pytesseract.image_to_data(pil, output_type=pytesseract.Output.DICT)
    boxes = []
    n = len(boxes_raw['text'])
    for i in range(n):
        txt = boxes_raw['text'][i].strip()
        if txt:
            x = boxes_raw['left'][i]
            y = boxes_raw['top'][i]
            w = boxes_raw['width'][i]
            h = boxes_raw['height'][i]
            boxes.append({'text': txt, 'bbox': [int(x), int(y), int(x + w), int(y + h)], 'conf': int(boxes_raw['conf'][i])})
    return {'text': text.strip(), 'boxes': boxes}


if __name__ == '__main__':
    import cv2
    import sys
    img_path = sys.argv[1] if len(sys.argv) > 1 else 'examples/sample_text.jpg'
    img = cv2.cvtColor(cv2.imread(img_path), cv2.COLOR_BGR2RGB)
    print(read_text_from_image(img))
