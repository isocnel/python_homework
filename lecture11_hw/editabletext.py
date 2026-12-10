class EditableText:
    def __init__(self, text):
        self.text = text
        self.is_locked = False

    def replace(self, old, new):
        if self.is_locked:
            raise RuntimeError('документ заблокирован')

        self.text = self.text.replace(old, new)

    class Lock:
        def __init__(self, doc):
            self.doc = doc

        def __enter__(self):
            self.doc.is_locked = True
            return self.doc

        def __exit__(self, exc_type, exc_value, traceback):
            self.doc.is_locked = False

    def locked(self):
        return self.Lock(self)

doc = EditableText('кот и котенок')
doc.replace('кот', 'пёс')
assert doc.text == 'пёс и пёсенок'

try:
    with doc.locked() as current:
        assert current is doc
        doc.replace('пёс', 'кот')
    assert False, 'ожидали RuntimeError'
except RuntimeError as e:
    assert str(e) == 'документ заблокирован'

assert doc.text == 'пёс и пёсенок'
doc.replace('пёс', 'кот')
assert doc.text == 'кот и котенок'

try:
    with doc.locked():
        raise ValueError('ошибка в другом коде')
except ValueError:
    pass
doc.replace('котенок', 'щенок')
assert doc.text == 'кот и щенок'

print('задание 2: OK')
