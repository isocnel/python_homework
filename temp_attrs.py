from contextlib import contextmanager


@contextmanager
def temporary_attrs(obj, **changes):
    old = {}

    for name in changes:
        if name in vars(obj):
            old[name] = (True, vars(obj)[name])
        else:
            old[name] = (False, None)

    try:
        for name, value in changes.items():
            setattr(obj, name, value)

        yield obj

    finally:
        for name, (existed, value) in old.items():
            if existed:
                setattr(obj, name, value)
            elif name in vars(obj):
                delattr(obj, name)

# try/finally нужен, чтобы восстановление атрибутов выполнялось в любом случае, даже если внутри with возникнет исключение. Без finally временные изменения могли бы остаться у объекта, если выполнение блока прервалось ошибкой.
# vars(obj) проверяет атрибуты именно экземпляра, а не класса
# Если атрибут был у экземпляра, сохраняем его значение и восстанавливаем, а если его не было, после блока удаляем его, чтобы он снова брался из класса либо отсутствовал совсем.
