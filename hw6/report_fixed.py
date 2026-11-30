from collections import deque
from itertools import groupby


def read_orders(path):
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                yield line.split(',')


def totals_by_user(orders):
    result = {}

    for user, amount in orders:
        result[user] = result.get(user, 0) + float(amount)

    return result


def has_large_orders(orders, threshold=1000):
    return any(float(o[1]) > threshold for o in orders)


def vip_over_limit(totals, vip_users, vip_limits):
    result = []

    for user, limit in zip(vip_users, vip_limits):
        if totals.get(user, 0) > limit:
            result.append(user)

    return result


def last_orders(path, n=5):
    with open(path, encoding='utf-8') as f:
        lines = deque(f, maxlen=n)

    return [line.strip() for line in lines]


def build_report(path, vip_users, vip_limits):
    orders = read_orders(path)
    count = 0
    totals = {}
    has_large = False

    for user, amount in orders:
        amount = float(amount)
        count += 1
        totals[user] = totals.get(user, 0) + amount

        if amount > 1000:
            has_large = True

    return {
        'orders': count,
        'totals': totals,
        'has_large': has_large,
        'vip_over_limit': vip_over_limit(totals, vip_users, vip_limits),
        'last': last_orders(path, 3),
    }
