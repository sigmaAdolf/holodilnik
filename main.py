from decimal import Decimal
import datetime

DATE_FORMAT = '%Y-%m-%d'


def add(items, title, amount, expiration_date=None):
    """Добавляет партию продукта в холодильник."""
    if isinstance(amount, str):
        amount = Decimal(amount)
    elif isinstance(amount, float):
        amount = Decimal(str(amount))

    if isinstance(expiration_date, str):
        expiration_date = datetime.datetime.strptime(
            expiration_date, DATE_FORMAT
        ).date()
    elif isinstance(expiration_date, datetime.datetime):
        expiration_date = expiration_date.date()

    if title not in items:
        items[title] = []

    items[title].append({
        'amount': amount,
        'expiration_date': expiration_date,
    })


def add_by_note(items, note):
    """Добавляет продукт по текстовому описанию."""
    parts = note.split()
    if not parts:
        raise ValueError('Пустая запись о продукте')

    expiration_date = None
    try:
        datetime.datetime.strptime(parts[-1], DATE_FORMAT)
    except ValueError:
        pass
    else:
        expiration_date = parts.pop()

    if not parts:
        raise ValueError('В записи не указано количество продукта')

    amount = Decimal(parts.pop())
    title = ' '.join(parts)
    if not title:
        raise ValueError('В записи не указано название продукта')

    add(items, title, amount, expiration_date)


def find(items, needle):
    """Ищет продукты, в названии которых есть заданная строка."""
    needle = needle.lower()
    found = []
    for title in items:
        if needle in title.lower():
            found.append(title)
    return found


def get_amount(items, needle):
    """Возвращает суммарное количество продукта по всем найденным партиям."""
    total = Decimal('0')
    for title in find(items, needle):
        for batch in items[title]:
            total += batch['amount']
    return total


def get_expired(items, in_advance_days=0):
    """Возвращает список кортежей (продукт, количество) с истёкшим сроком."""
    check_date = datetime.date.today() + datetime.timedelta(
        days=in_advance_days
    )
    expired = []

    for title, batches in items.items():
        expired_amount = Decimal('0')
        for batch in batches:
            expiration_date = batch['expiration_date']
            if expiration_date is not None and expiration_date <= check_date:
                expired_amount += batch['amount']
        if expired_amount > 0:
            expired.append((title, expired_amount))

    return expired


if __name__ == '__main__':
    today = datetime.date.today()

    goods = {
        'Пельмени Универсальные': [
            {
                'amount': Decimal('0.5'),
                'expiration_date': today - datetime.timedelta(days=1),
            },
            {
                'amount': Decimal('2'),
                'expiration_date': today + datetime.timedelta(days=1),
            },
        ],
        'Вода': [
            {'amount': Decimal('1.5'), 'expiration_date': None},
        ],
    }

    # Проверка add(): новая партия уже существующего продукта.
    add(goods, 'Пельмени Универсальные', Decimal('1'), '2099-01-01')
    assert goods['Пельмени Универсальные'][-1] == {
        'amount': Decimal('1'),
        'expiration_date': datetime.date(2099, 1, 1),
    }

    # Проверка add(): новый продукт без срока годности.
    add(goods, 'Яйца', 10)
    assert goods['Яйца'] == [
        {'amount': 10, 'expiration_date': None},
    ]

    # Проверка add_by_note(): с датой и без даты.
    add_by_note(goods, 'Молоко 2.5 2099-02-01')
    assert goods['Молоко'] == [
        {
            'amount': Decimal('2.5'),
            'expiration_date': datetime.date(2099, 2, 1),
        },
    ]

    add_by_note(goods, 'Сыр Российский 0.4')
    assert goods['Сыр Российский'] == [
        {'amount': Decimal('0.4'), 'expiration_date': None},
    ]

    # Проверка find(): поиск без учёта регистра.
    assert find(goods, 'пельмени') == ['Пельмени Универсальные']
    assert find(goods, 'СЫР') == ['Сыр Российский']
    assert find(goods, 'квас') == []

    # Проверка get_amount(): суммирование всех партий.
    assert get_amount(goods, 'пельмени') == Decimal('3.5')
    assert get_amount(goods, 'Вода') == Decimal('1.5')
    assert get_amount(goods, 'квас') == Decimal('0')

    # Проверка get_expired(): возвращает кортежи (продукт, количество).
    assert get_expired(goods) == [
        ('Пельмени Универсальные', Decimal('0.5')),
    ]
    assert get_expired(goods, 1) == [
        ('Пельмени Универсальные', Decimal('2.5')),
    ]

    future_goods = {
        'Завтра': [
            {
                'amount': Decimal('1'),
                'expiration_date': today + datetime.timedelta(days=1),
            },
        ],
        'Через сто лет': [
            {
                'amount': Decimal('1'),
                'expiration_date': today + datetime.timedelta(days=36500),
            },
        ],
    }
    assert get_expired(future_goods) == []
    assert get_expired(future_goods, 1) == [('Завтра', Decimal('1'))]
    assert get_expired(future_goods, 36500) == [
        ('Завтра', Decimal('1')),
        ('Через сто лет', Decimal('1')),
    ]

    print('Все проверки пройдены.')
