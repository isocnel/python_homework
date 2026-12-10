from contextlib import contextmanager


@contextmanager
def temporary_attrs(obj, **changes):
    old = {}

    slots = getattr(type(obj), '__slots__', ())
    if isinstance(slots, str):
        slots = (slots,)

    for name in changes:
        if hasattr(obj, '__dict__') and name in vars(obj):
            old[name] = (True, getattr(obj, name))
        elif name in slots and hasattr(obj, name):
            old[name] = (True, getattr(obj, name))
        else:
            old[name] = (False, None)

    try:
        for name, value in changes.items():
            setattr(obj, name, value)

        yield obj

    finally:
        for name in changes:
            if old[name][0]:
                setattr(obj, name, old[name][1])
            else:
                try:
                    delattr(obj, name)
                except AttributeError:
                    pass

class Settings:
    debug = False

    def __init__(self):
        self.timeout = 10

s = Settings()
with temporary_attrs(s, timeout=1, debug=True, region='eu') as current:
    assert current is s
    assert (s.timeout, s.debug, s.region) == (1, True, 'eu')

assert s.timeout == 10
assert s.debug is False
assert not hasattr(s, 'region')
assert 'debug' not in vars(s)

try:
    with temporary_attrs(s, timeout=0):
        raise RuntimeError('упали')
except RuntimeError:
    pass
assert s.timeout == 10

class Slotted:
    __slots__ = ('a',)

    def __init__(self):
        self.a = 1

sl = Slotted()
try:
    with temporary_attrs(sl, a=2, b=3):
        assert False, 'тело не должно выполниться'
except AttributeError:
    pass
assert sl.a == 1

print('задание 1: OK')

"""getattr() просто получает значение атрибута, даже если он находится в классе. Если потом сохранить это значение обратно через setattr(), атрибут появится уже в самом объекте, а не в классе. Поэтому нужно учитывать, где атрибут находился изначально, чтобы после временных изменений всё вернулось как было."""
