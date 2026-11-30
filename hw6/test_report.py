import importlib
import sys
import tempfile
import os

module = importlib.import_module(
    sys.argv[1] if len(sys.argv) > 1 else 'report_fixed'
)


def make_file(text):
    f = tempfile.NamedTemporaryFile(
        mode='w', encoding='utf-8', delete=False
    )
    f.write(text)
    f.close()
    return f.name


# Чтение файла
path = make_file('anna,100\nbob,50\n')
assert list(module.read_orders(path)) == [
    ['anna', '100'],
    ['bob', '50']
]
os.unlink(path)


# Суммы пользователей, даже если заказы не подряд
assert module.totals_by_user([
    ['anna', '100'],
    ['bob', '50'],
    ['anna', '700']
]) == {'anna': 800.0, 'bob': 50.0}


#  Проверка крупных заказов
assert module.has_large_orders([['anna', '100']]) is False
assert module.has_large_orders([['anna', '1500']]) is True
assert module.has_large_orders([]) is False


# VIP-клиенты
assert module.vip_over_limit(
    {'anna': 800, 'bob': 80, 'kate': 300},
    ['anna', 'bob', 'kate'],
    [500, 10]
) == ['anna', 'bob']


# Последние строки файла
path = make_file('one\ntwo\nthree\nfour\n')
assert module.last_orders(path, 2) == ['three', 'four']
os.unlink(path)


#Полный отчет
path = make_file('anna,100\nbob,50\n\nanna,700\nkate,300\nbob,30\n')

report = module.build_report(
    path,
    ['anna', 'bob', 'kate'],
    [500, 10]
)

assert report == {
    'orders': 5,
    'totals': {'anna': 800.0, 'bob': 80.0, 'kate': 300.0},
    'has_large': False,
    'vip_over_limit': ['anna', 'bob'],
    'last': ['anna,700', 'kate,300', 'bob,30']
}

os.unlink(path)

print('Все проверки пройдены!')
