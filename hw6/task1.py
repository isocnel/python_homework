import csv
import heapq
import random
import tracemalloc
from datetime import date, timedelta


def read_sales(path, errors=None):
    with open(path, encoding='utf-8') as f:
        reader = csv.reader(f)
        header_found = False

        for row in reader:
            text = ','.join(row)

            if not row or not text.strip() or text.lstrip().startswith('#'):
                continue

            if not header_found:
                header_found = True
                continue

            try:
                if len(row) != 5:
                    raise ValueError

                date, category, product, qty, price = row

                yield {
                    'date': date,
                    'category': category,
                    'product': product,
                    'qty': int(qty),
                    'price': float(price)
                }

            except ValueError:
                if errors is not None:
                    errors.append((reader.line_num, text))


def daily_revenue(rows):
    current_date = None
    total = 0

    for row in rows:
        date = row['date']
        revenue = row['qty'] * row['price']

        if current_date is None:
            current_date = date

        if date != current_date:
            yield current_date, round(total, 2)
            current_date = date
            total = 0

        total += revenue

    if current_date is not None:
        yield current_date, round(total, 2)


def running_revenue(daily):
    total = 0

    for date, revenue in daily:
        total += revenue
        yield date, round(total, 2)


def revenue_by_category(rows):
    result = {}

    for row in rows:
        category = row['category']
        revenue = row['qty'] * row['price']

        result[category] = result.get(category, 0) + revenue

    return {key: round(value, 2) for key, value in result.items()}


def best_days(daily, n=3):
    return heapq.nlargest(n, daily, key=lambda x: x[1])


SAMPLE = '''# выгрузка продаж
date,category,product,qty,price

2026-10-01,books,Dune,2,500
2026-10-01,food,tea,3,120.5
2026-10-02,books,Solaris,1,450
# комментарий посреди файла
2026-10-02,food,coffee,много,300
2026-10-02,toys,ball,4,250
2026-10-03,food,tea,10,120.5
2026-10-03,books,Dune
'''


def make_big(path='sales_big.csv', days=365, rows_per_day=3000):
    random.seed(0)
    cats = {
        'books': ['Dune', 'Solaris'],
        'food': ['tea', 'coffee'],
        'toys': ['ball', 'lego']
    }
    start = date(2025, 1, 1)

    with open(path, 'w', encoding='utf-8') as f:
        f.write('date,category,product,qty,price\n')

        for d in range(days):
            day = (start + timedelta(days=d)).isoformat()

            for _ in range(rows_per_day):
                c = random.choice(list(cats))
                qty = random.randint(1, 5) if random.random() > 0.001 else 'oops'

                f.write(
                    f'{day},{c},{random.choice(cats[c])},'
                    f'{qty},{random.randint(50, 900)}\n'
                )


if __name__ == '__main__':
    import types

    with open('sales_sample.csv', 'w', encoding='utf-8') as f:
        f.write(SAMPLE)

    errors = []
    rows = list(read_sales('sales_sample.csv', errors))

    assert len(rows) == 5
    assert rows[1] == {
        'date': '2026-10-01',
        'category': 'food',
        'product': 'tea',
        'qty': 3,
        'price': 120.5
    }
    assert [no for no, _ in errors] == [8, 11]

    daily = list(daily_revenue(read_sales('sales_sample.csv')))
    assert daily == [
        ('2026-10-01', 1361.5),
        ('2026-10-02', 1450.0),
        ('2026-10-03', 1205.0)
    ]

    assert list(running_revenue(iter(daily))) == [
        ('2026-10-01', 1361.5),
        ('2026-10-02', 2811.5),
        ('2026-10-03', 4016.5)
    ]

    assert revenue_by_category(read_sales('sales_sample.csv')) == {
        'books': 1450.0,
        'food': 1566.5,
        'toys': 1000.0
    }

    assert best_days(daily_revenue(read_sales('sales_sample.csv')), 2) == [
        ('2026-10-02', 1450.0),
        ('2026-10-01', 1361.5)
    ]

    assert isinstance(read_sales('sales_sample.csv'), types.GeneratorType)
    assert isinstance(daily_revenue([]), types.GeneratorType)

    # Проверка на большом файле
    make_big()

    tracemalloc.start()
    result = best_days(daily_revenue(read_sales('sales_big.csv')))
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print('Лучшие дни:', result)
    print(f'Пик памяти: {peak / 1024:.2f} КБ')

    # Пик памяти: 39.49 КБ

    # Если файл не упорядочен по датам, daily_revenue будет считать одну дату несколько раз, если она встречаетсяв разных местах файла. В этом случае можно использовать словарь с датами и выручкой, но потребуеься память для хранения всех дат и их сумм.
