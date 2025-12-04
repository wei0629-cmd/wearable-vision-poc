import numpy as np
from src.detection import Detector


def test_detector_runs_on_blank_image():
    # Create a blank RGB image
    img = (np.ones((320, 320, 3), dtype='uint8') * 255)
    # avoid auto-downloading heavy weights in CI/tests by disabling load
    det = Detector(load_model=False)
    results = det.predict(img, conf_thresh=0.1)
    # test should run without exceptions — results may be empty when model not present
    assert isinstance(results, list)


if __name__ == '__main__':
    print('Running detection smoke test...')
    test_detector_runs_on_blank_image()
    print('OK')
