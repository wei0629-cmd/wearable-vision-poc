import json
import os
from typing import Optional

DATA_PATH = os.path.join(os.path.dirname(__file__), 'data', 'labels.json')


def _load_data():
    try:
        with open(DATA_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


_LABELS = _load_data()


def translate(label: str, lang: Optional[str] = 'zh') -> str:
    """Translate label to requested language (default zh). Falls back to original label if not found."""
    if not label:
        return label
    key = label.lower()
    entry = _LABELS.get(key)
    if not entry:
        # try slight variants (spaces vs no spaces)
        key2 = key.replace('_', ' ')
        entry = _LABELS.get(key2)
    if not entry:
        return label
    if lang is None or lang == 'en':
        # no translation requested
        return label
    return entry.get(lang, label)


if __name__ == '__main__':
    print('Loaded labels count:', len(_LABELS))
    print('translate person->', translate('person'))
