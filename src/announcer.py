"""
Announcer: handles min_conf filtering and debounce (repeat suppression) logic for spoken events.

API:
- Announcer(min_conf=0.3, debounce_s=3.0)
- should_announce(label, bbox, conf, now=None) -> bool (and records timestamp when announcing)

Keying strategy: label + rounded center coordinates to bucket nearby detections together.
"""
from typing import Tuple
import time


def _center_key(bbox: Tuple[float, float, float, float], bucket_size: int = 80) -> Tuple[int, int]:
    x1, y1, x2, y2 = bbox
    cx = (x1 + x2) / 2.0
    cy = (y1 + y2) / 2.0
    return (int(cx // bucket_size), int(cy // bucket_size))


class Announcer:
    def __init__(self, min_conf: float = 0.3, debounce_s: float = 3.0):
        self.min_conf = float(min_conf)
        self.debounce_s = float(debounce_s)
        # store last announce time for a (label, center_bucket)
        self._last = {}  # (label, cx_bucket, cy_bucket) -> timestamp

    def _key(self, label: str, bbox: Tuple[float, float, float, float]):
        return (label.lower(),) + _center_key(bbox)

    def should_announce(self, label: str, bbox: Tuple[float, float, float, float], conf: float, now: float = None) -> bool:
        """Return True if this detection should be announced (conf >= min_conf and not recently announced).
        Also updates last-announced timestamp when returning True.
        """
        if conf is None:
            return False
        if conf < self.min_conf:
            return False
        now = now if now is not None else time.time()
        k = self._key(label, bbox)
        last = self._last.get(k)
        if last is not None and (now - last) < self.debounce_s:
            return False
        # record announcement time
        self._last[k] = now
        return True

    def reset(self):
        """Reset stored state (useful for tests)."""
        self._last.clear()


if __name__ == '__main__':
    a = Announcer(min_conf=0.5, debounce_s=2.0)
    bbox = (0,0,100,100)
    print(a.should_announce('person', bbox, 0.6))
    print(a.should_announce('person', bbox, 0.6))
    time.sleep(2.1)
    print(a.should_announce('person', bbox, 0.6))
