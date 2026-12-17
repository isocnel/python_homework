import pandas as pd

def clean_orders(raw):
    df = raw.copy()
    df['created_at'] = pd.to_datetime(df['created_at'], errors='coerce')
    df['city'] = df['city'].str.strip().str.lower()
    df['city'] = df['city'].replace({
        'москва': 'Москва',
        'санкт-петербург': 'Санкт-Петербург',
        'казань': 'Казань'
    })
    df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')
    df['price'] = df['price'].str.replace(' ', '', regex=False)
    df['price'] = df['price'].str.replace('₽', '', regex=False)
    df['price'] = df['price'].str.replace(r'[^0-9.]', '', regex=True)
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    df['status'] = df['status'].str.strip().str.lower()

    df = df.dropna(subset=['created_at', 'city', 'quantity', 'price'])
    df = df[(df['quantity'] > 0) & (df['price'] > 0)]
    df['revenue'] = df['quantity'] * df['price']
    df = df.reset_index(drop=True)

    return df

raw = pd.DataFrame({
    'order_id': [101, 102, 103, 104, 105],
    'created_at': ['2026-10-01', '2026-10-02', '2026-10-03', 'неизвестно', '2026-10-05'],
    'city': [' Москва ', 'санкт-петербург', 'Казань', 'Москва', None],
    'category': ['книги', 'игры', 'книги', 'игры', 'книги'],
    'quantity': ['2', '1', '—', '3', '1'],
    'price': ['1 250 ₽', '990 ₽', '800 ₽', '0 ₽', '500 ₽'],
    'status': [' Оплачен ', 'ОПЛАЧЕН', 'оплачен', 'отменен', 'оплачен'],
    'customer_id': [1, 2, 3, 4, 5],
})
source = raw.copy(deep=True)
clean = clean_orders(raw)

assert raw.equals(source)
assert clean['order_id'].tolist() == [101, 102]
assert clean['city'].tolist() == ['Москва', 'Санкт-Петербург']
assert clean['status'].tolist() == ['оплачен', 'оплачен']
assert clean['revenue'].tolist() == [2500, 990]
assert str(clean['created_at'].dtype).startswith('datetime64')
