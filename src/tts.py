"""
Simple offline TTS wrapper using pyttsx3. Keeps an async-friendly API surface.
"""
import pyttsx3
from typing import List, Dict, Optional

_engine = None


def _ensure_engine():
    global _engine
    if _engine is None:
        _engine = pyttsx3.init()
    return _engine


def list_voices() -> List[Dict[str, str]]:
    """Return available system voices as list of dicts {id, name, languages}.
    Useful to inspect and pick a Chinese voice on the system.
    """
    engine = _ensure_engine()
    voices = []
    for v in engine.getProperty('voices'):
        # voice.languages may be a list of language codes; fallback to name
        langs = []
        try:
            langs = [l.decode('utf-8') if isinstance(l, bytes) else str(l) for l in getattr(v, 'languages', [])]
        except Exception:
            langs = [str(getattr(v, 'id', ''))]
        voices.append({'id': getattr(v, 'id', ''), 'name': getattr(v, 'name', ''), 'languages': ','.join(langs)})
    return voices


def get_current_language() -> str:
    """Return a simple language code for the currently selected voice ('zh' if Chinese, else 'en').
    This is a heuristic: checks the chosen voice's languages and name for 'zh' or 'chinese'.
    """
    engine = _ensure_engine()
    try:
        cur = engine.getProperty('voice')
    except Exception:
        return 'en'

    for v in engine.getProperty('voices'):
        vid = getattr(v, 'id', '') or ''
        name = getattr(v, 'name', '') or ''
        langs = []
        try:
            langs = [l.decode('utf-8') if isinstance(l, bytes) else str(l) for l in getattr(v, 'languages', [])]
        except Exception:
            langs = []
        if cur == vid or cur == name:
            if any('zh' in l.lower() for l in langs) or 'chinese' in name.lower():
                return 'zh'
            return 'en'
    # fallback: try searching all voices for zh
    for v in engine.getProperty('voices'):
        name = getattr(v, 'name', '') or ''
        langs = []
        try:
            langs = [l.decode('utf-8') if isinstance(l, bytes) else str(l) for l in getattr(v, 'languages', [])]
        except Exception:
            langs = []
        if any('zh' in l.lower() for l in langs) or 'chinese' in name.lower():
            return 'zh'
    return 'en'


def init_tts(voice: Optional[str] = None, rate: int = 160):
    """Initialize engine optionally selecting a voice by substring match (id or name).

    If voice is a language code like 'zh' or a substring of voice name/id it will attempt to select it.
    """
    engine = _ensure_engine()
    engine.setProperty('rate', rate)
    if voice is None:
        return

    # allow language code 'zh' or direct voice name/id
    voices = engine.getProperty('voices')
    picked = None
    v_lower = voice.lower()
    for v in voices:
        name = getattr(v, 'name', '') or ''
        vid = getattr(v, 'id', '') or ''
        langs = []
        try:
            langs = [l.decode('utf-8') if isinstance(l, bytes) else str(l) for l in getattr(v, 'languages', [])]
        except Exception:
            langs = []
        if v_lower in name.lower() or v_lower in vid.lower() or any(v_lower in l.lower() for l in langs):
            picked = v
            break

    if picked is not None:
        try:
            engine.setProperty('voice', picked.id)
        except Exception:
            # fallback to id or pass
            try:
                engine.setProperty('voice', picked.name)
            except Exception:
                pass


def speak(text: str):
    """Speak text synchronously. For PoC use only."""
    engine = _ensure_engine()
    if engine is not None:
        engine.say(text)
        engine.runAndWait()


if __name__ == '__main__':
    speak('Hello — this is a test from wearable vision proof of concept.')
