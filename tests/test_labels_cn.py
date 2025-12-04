from src.labels import translate


def test_translate_known_labels():
    assert translate('person') == '人'
    assert translate('Person') == '人'
    assert translate('bottle') == '瓶子'


def test_translate_unknown_label():
    assert translate('some_random_label') == 'some_random_label'


if __name__ == '__main__':
    print('labels cn tests...')
    test_translate_known_labels()
    test_translate_unknown_label()
    print('ok')
