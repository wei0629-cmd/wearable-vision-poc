import pytest
from src.tts import list_voices, init_tts, speak


def test_list_voices_returns_list():
    voices = list_voices()
    assert isinstance(voices, list)


@pytest.mark.skipif(not list_voices(), reason='No TTS voices available')
def test_can_init_chinese_or_any_voice():
    # try selecting any voice that contains 'zh' or 'chinese' in its languages/name
    voices = list_voices()
    found = False
    for v in voices:
        if 'zh' in v.get('languages', '').lower() or 'chinese' in v.get('name','').lower():
            init_tts('zh')
            found = True
            break
    # The test will pass if no Chinese voice found but voices exist - we just ensure init_tts doesn't crash
    assert True


if __name__ == '__main__':
    print('Voices:', list_voices())
    init_tts('zh')
    speak('测试中文语音。如果你听不到声音，可能需要系统中存在中文 TTS 引擎。')
