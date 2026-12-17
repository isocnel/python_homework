import pandas as pd

def city_report(orders, targets):
    df = orders.copy()
    targets_copy = targets.copy()

    # только оплаченные заказы
    df = df[df['status'] == 'оплачен']

    report = df.groupby('city').agg(
        orders=('order_id', 'count'),
        customers=('customer_id', 'nunique'),
        revenue=('revenue', 'sum'),
        average_check=('revenue', 'mean')
    ).reset_index()

    # менеджеры и планы
    report = report.merge(
        targets_copy,
        on='city',
        how='left',
        validate='one_to_one'
    )

    # разница между выручкой и планом
    report['target_gap'] = report['revenue'] - report['target']

    report = report.sort_values('revenue', ascending=False)

    return report.reset_index(drop=True)

orders = pd.DataFrame({
    'order_id': [1, 2, 3, 4],
    'city': ['Москва', 'Москва', 'Казань', 'Санкт-Петербург'],
    'customer_id': [10, 11, 10, 12],
    'status': ['оплачен', 'оплачен', 'оплачен', 'отменен'],
    'revenue': [1500, 500, 700, 900],
})
targets = pd.DataFrame({
    'city': ['Москва', 'Санкт-Петербург', 'Казань'],
    'manager': ['Алина', 'Борис', 'Вера'],
    'target': [1800, 1000, 800],
})
report = city_report(orders, targets)

assert report['city'].tolist() == ['Москва', 'Казань']
moscow = report.loc[report['city'] == 'Москва'].iloc[0]
assert (moscow['orders'], moscow['customers'], moscow['revenue']) == (2, 2, 2000)
assert moscow['manager'] == 'Алина' and moscow['target_gap'] == 200
