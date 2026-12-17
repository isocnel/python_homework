import pandas as pd

# Создаём таблицу заказов
orders = pd.DataFrame({
    'created_at': ['2026-10-01', '2026-10-15', '2026-11-02', '2026-11-10', '2026-11-20'],
    'category': ['книги', 'игры', 'книги', 'игры', 'книги'],
    'status': ['оплачен', 'оплачен', 'оплачен', 'оплачен', 'отменен'],
    'revenue': [2500, 1000, 3000, 1500, 500]
})

orders['created_at'] = pd.to_datetime(orders['created_at'])


def monthly_category_pivot(orders):
    df = orders.copy()

    df = df[df['status'] == 'оплачен']

    df['month'] = df['created_at'].dt.to_period('M')

    result = df.pivot_table(
        index='month',
        columns='category',
        values='revenue',
        aggfunc='sum',
        fill_value=0
    )

    return result


# Строим сводную таблицу
pivot = monthly_category_pivot(orders)

print(pivot)

# Делаем выводы
month = pivot.sum(axis=1).idxmax()
category = pivot.sum(axis=0).idxmax()

print('Больше всего выручки в месяце:', month)
print('Самая прибыльная категория:', category)
