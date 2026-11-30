from datetime import date, timedelta


class DateRange:
    def __init__(self, start, stop, step=1):
        if step <= 0:
            raise ValueError('step должен быть положительным')

        self.start = start
        self.stop = stop
        self.step = step

    def __len__(self):
        days = (self.stop - self.start).days

        if days <= 0:
            return 0

        return (days + self.step - 1) // self.step

    def __iter__(self):
        current = self.start

        while current < self.stop:
            yield current
            current += timedelta(days=self.step)

    def __getitem__(self, index):
        if not isinstance(index, int):
            raise TypeError('индекс должен быть целым числом')

        length = len(self)

        if index < 0:
            index += length

        if index < 0 or index >= length:
            raise IndexError('индекс за пределами диапазона')

        return self.start + timedelta(days=index * self.step)

    def __contains__(self, value):
        if not isinstance(value, date):
            return False

        days = (value - self.start).days

        return (
            0 <= days < (self.stop - self.start).days
            and days % self.step == 0
        )

    def __reversed__(self):
        for i in range(len(self) - 1, -1, -1):
            yield self[i]

    def __repr__(self):
        return f'DateRange({self.start!r}, {self.stop!r}, {self.step})'

    def __eq__(self, other):
        if not isinstance(other, DateRange):
            return False

        return (
            self.start == other.start
            and self.stop == other.stop
            and self.step == other.step
        )


if __name__ == '__main__':
    r = DateRange(date(2026, 10, 1), date(2026, 10, 11), 3)

    assert list(r) == [
        date(2026, 10, 1),
        date(2026, 10, 4),
        date(2026, 10, 7),
        date(2026, 10, 10)
    ]

    assert list(r) == list(r)
    assert sum(1 for a in r for b in r) == 16

    assert len(r) == 4
    assert len(DateRange(date(2026, 1, 1), date(2026, 1, 1))) == 0
    assert len(DateRange(date(2026, 1, 5), date(2026, 1, 1))) == 0

    assert r[0] == date(2026, 10, 1)
    assert r[-1] == date(2026, 10, 10)

    try:
        r[4]
        assert False, 'ожидали IndexError'
    except IndexError:
        pass

    assert date(2026, 10, 7) in r
    assert date(2026, 10, 8) not in r
    assert date(2026, 10, 13) not in r

    assert list(reversed(r))[0] == date(2026, 10, 10)

    assert repr(r) == (
        'DateRange(datetime.date(2026, 10, 1), '
        'datetime.date(2026, 10, 11), 3)'
    )

    assert DateRange(date(2026, 1, 1), date(2026, 1, 3)) == (
        DateRange(date(2026, 1, 1), date(2026, 1, 3))
    )

    big = DateRange(date(1, 1, 1), date(9999, 12, 31))

    assert date(2026, 10, 17) in big
    assert len(big) == 3652058

    # Если бы __iter__ возвращал self, объект сам был бы итератором и хранил бы текущую позицию. При вложенных циклах внутренний цикл продолжал бы использовать тот же итератор, что и внешний. В результате итератор закончился бы раньше, и вложенные циклы работали бы неправильно. А здесь каждый проход создаётся заново, поэтому такой проблемы нет.
