import numpy as np
from PIL import Image, ImageDraw

try:
    import shutil

    try:
        from src.ocr import read_text_from_image
        _HAS_OCR = True
    except Exception:
        _HAS_OCR = False
    _HAS_OCR = True
except Exception:
    _HAS_OCR = False

try:
    from src.tts import speak
    _HAS_TTS = True
except Exception:
    _HAS_TTS = False


def create_text_image(text='Hello world', size=(320,120)):
    img = Image.new('RGB', size, color=(255,255,255))
    d = ImageDraw.Draw(img)
    # use default PIL font for portability
    d.text((10,10), text, fill=(0,0,0))
    return np.array(img)


def test_ocr_on_synthetic_image():
    # skip if module missing or tesseract executable not available
    if not _HAS_OCR or shutil.which('tesseract') is None:
        print('Skipping OCR test: pytesseract or tesseract executable not available')
        return
    img = create_text_image('Test 123')
    res = read_text_from_image(img)
    assert isinstance(res, dict)
    assert 'text' in res


def test_tts_smoke():
    if not _HAS_TTS:
        print('Skipping TTS test: pyttsx3 not available')
        return
    # Make sure TTS runs without raising (silently works on headless/non-audio env too)
    speak('Unit test speech. If no audio device, this should not crash.')


if __name__ == '__main__':
    test_ocr_on_synthetic_image()
    test_tts_smoke()
    print('OCR/TTS smoke tests passed')
