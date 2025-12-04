import time
from src.announcer import Announcer


def test_min_conf_filter():
    a = Announcer(min_conf=0.5, debounce_s=1.0)
    bbox = (0, 0, 10, 10)
    assert not a.should_announce('person', bbox, 0.4, now=0.0)
    assert a.should_announce('person', bbox, 0.6, now=0.0)


def test_debounce_behavior():
    a = Announcer(min_conf=0.3, debounce_s=2.0)
    bbox = (0, 0, 100, 100)
    t0 = 100.0
    assert a.should_announce('person', bbox, 0.8, now=t0) == True
    # within debounce window
    assert a.should_announce('person', bbox, 0.9, now=t0 + 1.0) == False
    # after debounce window
    assert a.should_announce('person', bbox, 0.9, now=t0 + 2.1) == True


def test_different_positions_are_different():
    a = Announcer(min_conf=0.3, debounce_s=2.0)
    bbox1 = (0, 0, 100, 100)
    bbox2 = (200, 0, 300, 100)
    t0 = 2000.0
    assert a.should_announce('person', bbox1, 0.8, now=t0) == True
    assert a.should_announce('person', bbox2, 0.8, now=t0 + 1.0) == True


if __name__ == '__main__':
    test_min_conf_filter()
    test_debounce_behavior()
    test_different_positions_are_different()
    print('announcer tests OK')
