"""
Тесты для Лабы №2: Лямбда и замыкания + рекурсия
Минимум 5 тестов на проверку функциональности.
"""

from core.domain import Category, Transaction
from core.recursion import (
    count_categories_recursive,
    flatten_categories,
    get_category_depth,
    sum_expenses_recursive,
)
from core.transforms import (
    by_amount_range,
    by_category,
    by_date_range,
    by_type,
    combine_filters,
    filter_transactions,
)


def test_closure_by_category():
    """Тест 1: Проверка замыкания by_category"""
    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat_food",
            amount=-1000,
            ts="2025-01-01T10:00:00",
            note="Test",
        ),
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat_transport",
            amount=-2000,
            ts="2025-01-02T10:00:00",
            note="Test",
        ),
        Transaction(
            id="t3",
            account_id="acc1",
            cat_id="cat_food",
            amount=-1500,
            ts="2025-01-03T10:00:00",
            note="Test",
        ),
    )

    # Создаём фильтр через замыкание
    food_filter = by_category("cat_food")

    # Проверяем, что замыкание работает
    assert food_filter(transactions[0]) is True
    assert food_filter(transactions[1]) is False
    assert food_filter(transactions[2]) is True

    # Применяем фильтр
    filtered = filter_transactions(transactions, food_filter)
    assert len(filtered) == 2
    assert all(t.cat_id == "cat_food" for t in filtered)


def test_closure_by_date_range():
    """Тест 2: Проверка замыкания by_date_range"""
    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat1",
            amount=-1000,
            ts="2025-01-15T10:00:00",
            note="Test",
        ),
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat1",
            amount=-2000,
            ts="2025-02-20T10:00:00",
            note="Test",
        ),
        Transaction(
            id="t3",
            account_id="acc1",
            cat_id="cat1",
            amount=-1500,
            ts="2025-03-25T10:00:00",
            note="Test",
        ),
    )

    # Создаём фильтр по диапазону дат
    date_filter = by_date_range("2025-02-01T00:00:00", "2025-02-28T23:59:59")

    # Проверяем работу замыкания
    assert date_filter(transactions[0]) is False
    assert date_filter(transactions[1]) is True
    assert date_filter(transactions[2]) is False

    # Применяем фильтр
    filtered = filter_transactions(transactions, date_filter)
    assert len(filtered) == 1
    assert filtered[0].id == "t2"


def test_closure_by_amount_range():
    """Тест 3: Проверка замыкания by_amount_range"""
    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat1",
            amount=-50000,
            ts="2025-01-01T10:00:00",
            note="Test",
        ),  # 500 тенге
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat1",
            amount=-150000,
            ts="2025-01-02T10:00:00",
            note="Test",
        ),  # 1500 тенге
        Transaction(
            id="t3",
            account_id="acc1",
            cat_id="cat1",
            amount=-300000,
            ts="2025-01-03T10:00:00",
            note="Test",
        ),  # 3000 тенге
    )

    # Фильтр по сумме от 1000 до 2000 тенге (100000-200000 тиын)
    amount_filter = by_amount_range(100000, 200000)

    # Проверяем работу замыкания
    assert amount_filter(transactions[0]) is False
    assert amount_filter(transactions[1]) is True
    assert amount_filter(transactions[2]) is False

    # Применяем фильтр
    filtered = filter_transactions(transactions, amount_filter)
    assert len(filtered) == 1
    assert filtered[0].id == "t2"


def test_combine_filters():
    """Тест 4: Проверка комбинации фильтров (замыканий)"""
    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat_food",
            amount=-100000,
            ts="2025-01-15T10:00:00",
            note="Test",
        ),
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat_food",
            amount=-200000,
            ts="2025-02-20T10:00:00",
            note="Test",
        ),
        Transaction(
            id="t3",
            account_id="acc1",
            cat_id="cat_transport",
            amount=-150000,
            ts="2025-02-15T10:00:00",
            note="Test",
        ),
    )

    # Комбинируем фильтры: cat_food + февраль
    cat_filter = by_category("cat_food")
    date_filter = by_date_range("2025-02-01T00:00:00", "2025-02-28T23:59:59")
    combined = combine_filters(cat_filter, date_filter)

    # Проверяем комбинированный фильтр
    assert combined(transactions[0]) is False  # cat_food, но не февраль
    assert combined(transactions[1]) is True  # cat_food и февраль
    assert combined(transactions[2]) is False  # февраль, но не cat_food

    # Применяем фильтр
    filtered = filter_transactions(transactions, combined)
    assert len(filtered) == 1
    assert filtered[0].id == "t2"


def test_flatten_categories_recursive():
    """Тест 5: Проверка рекурсивной функции flatten_categories"""
    categories = (
        Category(id="cat_food", name="Питание", parent_id=None, type="expense"),
        Category(id="cat_food_rest", name="Рестораны", parent_id="cat_food", type="expense"),
        Category(id="cat_food_groceries", name="Продукты", parent_id="cat_food", type="expense"),
        Category(
            id="cat_food_rest_fancy",
            name="Премиум рестораны",
            parent_id="cat_food_rest",
            type="expense",
        ),
        Category(id="cat_transport", name="Транспорт", parent_id=None, type="expense"),
    )

    # Получаем все категории с parent_id = None (корневые)
    root_cats = flatten_categories(categories, None)
    assert len(root_cats) >= 2  # Как минимум Питание и Транспорт

    # Получаем поддерево Питания
    food_tree = flatten_categories(categories, "cat_food")
    food_ids = {c.id for c in food_tree}

    # Проверяем, что в дереве есть все подкатегории
    assert "cat_food_rest" in food_ids
    assert "cat_food_groceries" in food_ids
    assert "cat_food_rest_fancy" in food_ids


def test_sum_expenses_recursive():
    """Тест 6: Проверка рекурсивного подсчёта расходов"""
    categories = (
        Category(id="cat_food", name="Питание", parent_id=None, type="expense"),
        Category(id="cat_food_rest", name="Рестораны", parent_id="cat_food", type="expense"),
        Category(id="cat_food_groceries", name="Продукты", parent_id="cat_food", type="expense"),
    )

    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat_food_rest",
            amount=-100000,
            ts="2025-01-01T10:00:00",
            note="Ресторан",
        ),  # 1000 тенге
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat_food_groceries",
            amount=-50000,
            ts="2025-01-02T10:00:00",
            note="Продукты",
        ),  # 500 тенге
        Transaction(
            id="t3",
            account_id="acc1",
            cat_id="cat_food_rest",
            amount=-30000,
            ts="2025-01-03T10:00:00",
            note="Кафе",
        ),  # 300 тенге
    )

    # Подсчёт расходов по категории "Питание" (включая подкатегории)
    total = sum_expenses_recursive(categories, transactions, "cat_food")

    # 100000 + 50000 + 30000 = 180000 тиын (1800 тенге)
    assert total == 180000, f"Ожидалось 180000, получено {total}"


def test_count_categories_recursive():
    """Тест 7 (бонус): Проверка рекурсивного подсчёта категорий"""
    categories = (
        Category(id="cat_food", name="Питание", parent_id=None, type="expense"),
        Category(id="cat_food_rest", name="Рестораны", parent_id="cat_food", type="expense"),
        Category(id="cat_food_groceries", name="Продукты", parent_id="cat_food", type="expense"),
        Category(
            id="cat_food_rest_fancy",
            name="Премиум рестораны",
            parent_id="cat_food_rest",
            type="expense",
        ),
    )

    # Подсчёт всех категорий с parent_id="cat_food"
    count = count_categories_recursive(categories, "cat_food")

    # cat_food_rest, cat_food_groceries, cat_food_rest_fancy = 3
    assert count == 3, f"Ожидалось 3, получено {count}"

    # Подсчёт корневых категорий
    root_count = count_categories_recursive(categories, None)
    assert root_count >= 1  # Как минимум cat_food


def test_get_category_depth():
    """Тест 8 (бонус): Проверка рекурсивного расчёта глубины"""
    categories = (
        Category(id="cat_food", name="Питание", parent_id=None, type="expense"),
        Category(id="cat_food_rest", name="Рестораны", parent_id="cat_food", type="expense"),
        Category(
            id="cat_food_rest_fancy",
            name="Премиум рестораны",
            parent_id="cat_food_rest",
            type="expense",
        ),
    )

    # Проверяем глубину
    assert get_category_depth(categories, "cat_food") == 0  # Корневая
    assert get_category_depth(categories, "cat_food_rest") == 1  # Первый уровень
    assert get_category_depth(categories, "cat_food_rest_fancy") == 2  # Второй уровень


def test_by_type_filter():
    """Тест 9 (бонус): Проверка фильтра по типу (доходы/расходы)"""
    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat_salary",
            amount=500000,
            ts="2025-01-01T10:00:00",
            note="Зарплата",
        ),
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat_food",
            amount=-100000,
            ts="2025-01-02T10:00:00",
            note="Продукты",
        ),
        Transaction(
            id="t3",
            account_id="acc1",
            cat_id="cat_freelance",
            amount=200000,
            ts="2025-01-03T10:00:00",
            note="Фриланс",
        ),
    )

    # Фильтр доходов
    income_filter = by_type("income")
    income_trans = filter_transactions(transactions, income_filter)
    assert len(income_trans) == 2
    assert all(t.amount > 0 for t in income_trans)

    # Фильтр расходов
    expense_filter = by_type("expense")
    expense_trans = filter_transactions(transactions, expense_filter)
    assert len(expense_trans) == 1
    assert all(t.amount < 0 for t in expense_trans)

