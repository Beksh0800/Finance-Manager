"""
Тесты для Лабы №1: Чистые функции + неизменяемость + HOF
Минимум 5 тестов на проверку функциональности.
"""

import pytest

from core.domain import Account, Budget, Category, Transaction
from core.transforms import (
    account_balance,
    add_transaction,
    load_seed,
    total_balance,
    update_budget,
)


def test_models_immutable():
    """Тест 1: Проверка иммутабельности моделей"""
    account = Account(id="acc1", name="Test", balance=100000, currency="KZT")

    # Попытка изменить поле должна вызвать ошибку
    with pytest.raises(AttributeError):
        account.balance = 200000

    transaction = Transaction(
        id="t1",
        account_id="acc1",
        cat_id="cat1",
        amount=1000,
        ts="2025-01-01T10:00:00",
        note="Test",
    )

    with pytest.raises(AttributeError):
        transaction.amount = 2000


def test_load_seed():
    """Тест 2: Проверка загрузки seed данных"""
    accounts, categories, transactions, budgets = load_seed("data/seed.json")

    # Проверяем, что загрузились данные
    assert len(accounts) >= 3, "Должно быть минимум 3 счёта"
    assert len(categories) >= 10, "Должно быть минимум 10 категорий"
    assert len(transactions) >= 100, "Должно быть минимум 100 транзакций"
    assert len(budgets) >= 3, "Должно быть минимум 3 бюджета"

    # Проверяем типы
    assert isinstance(accounts, tuple), "accounts должен быть tuple"
    assert isinstance(categories, tuple), "categories должен быть tuple"
    assert isinstance(transactions, tuple), "transactions должен быть tuple"
    assert isinstance(budgets, tuple), "budgets должен быть tuple"

    # Проверяем иммутабельность объектов
    assert isinstance(accounts[0], Account)
    assert isinstance(categories[0], Category)
    assert isinstance(transactions[0], Transaction)
    assert isinstance(budgets[0], Budget)


def test_add_transaction():
    """Тест 3: Проверка добавления транзакции (возврат новой коллекции)"""
    # Создаём исходный кортеж транзакций
    original_trans = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat1",
            amount=1000,
            ts="2025-01-01T10:00:00",
            note="Test 1",
        ),
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat1",
            amount=2000,
            ts="2025-01-02T10:00:00",
            note="Test 2",
        ),
    )

    # Новая транзакция
    new_trans = Transaction(
        id="t3",
        account_id="acc1",
        cat_id="cat1",
        amount=3000,
        ts="2025-01-03T10:00:00",
        note="Test 3",
    )

    # Добавляем транзакцию
    result = add_transaction(original_trans, new_trans)

    # Проверяем, что вернулась новая коллекция
    assert result is not original_trans, "Должна вернуться новая коллекция"
    assert len(result) == len(original_trans) + 1, "Размер должен увеличиться на 1"
    assert result[-1] == new_trans, "Новая транзакция должна быть в конце"

    # Проверяем, что оригинал не изменился
    assert len(original_trans) == 2, "Оригинальная коллекция не должна измениться"


def test_update_budget():
    """Тест 4: Проверка обновления бюджета (иммутабельно)"""
    # Создаём исходные бюджеты
    original_budgets = (
        Budget(id="bud1", cat_id="cat_food", limit=10000000, period="month"),
        Budget(id="bud2", cat_id="cat_transport", limit=5000000, period="month"),
    )

    # Обновляем лимит первого бюджета
    new_limit = 15000000
    result = update_budget(original_budgets, "bud1", new_limit)

    # Проверяем, что вернулась новая коллекция
    assert result is not original_budgets, "Должна вернуться новая коллекция"
    assert len(result) == len(original_budgets), "Размер не должен измениться"

    # Проверяем, что лимит обновился
    updated_budget = next(b for b in result if b.id == "bud1")
    assert updated_budget.limit == new_limit, "Лимит должен обновиться"

    # Проверяем, что оригинал не изменился
    original_budget = next(b for b in original_budgets if b.id == "bud1")
    assert original_budget.limit == 10000000, "Оригинальный бюджет не должен измениться"

    # Проверяем, что второй бюджет не изменился
    second_budget = next(b for b in result if b.id == "bud2")
    assert second_budget.limit == 5000000, "Другие бюджеты не должны измениться"


def test_account_balance_with_reduce():
    """Тест 5: Проверка расчёта баланса через reduce"""
    # Создаём тестовые транзакции
    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat1",
            amount=100000,  # +1000 тенге
            ts="2025-01-01T10:00:00",
            note="Доход",
        ),
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat2",
            amount=-30000,  # -300 тенге
            ts="2025-01-02T10:00:00",
            note="Расход",
        ),
        Transaction(
            id="t3",
            account_id="acc2",  # Другой счёт
            cat_id="cat1",
            amount=50000,
            ts="2025-01-03T10:00:00",
            note="Доход на другом счёте",
        ),
        Transaction(
            id="t4",
            account_id="acc1",
            cat_id="cat2",
            amount=-20000,  # -200 тенге
            ts="2025-01-04T10:00:00",
            note="Расход",
        ),
    )

    # Рассчитываем баланс для acc1
    balance = account_balance(transactions, "acc1")

    # 100000 - 30000 - 20000 = 50000 тиын
    assert balance == 50000, f"Баланс должен быть 50000, получено {balance}"

    # Рассчитываем баланс для acc2
    balance2 = account_balance(transactions, "acc2")
    assert balance2 == 50000, "Баланс acc2 должен быть 50000"

    # Рассчитываем баланс для несуществующего счёта
    balance3 = account_balance(transactions, "acc999")
    assert balance3 == 0, "Баланс несуществующего счёта должен быть 0"


def test_total_balance():
    """Тест 6 (бонус): Проверка суммарного баланса через map + reduce"""
    accounts = (
        Account(id="acc1", name="Account 1", balance=100000, currency="KZT"),
        Account(id="acc2", name="Account 2", balance=200000, currency="USD"),
    )

    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat1",
            amount=50000,
            ts="2025-01-01T10:00:00",
            note="+",
        ),
        Transaction(
            id="t2",
            account_id="acc2",
            cat_id="cat1",
            amount=30000,
            ts="2025-01-02T10:00:00",
            note="+",
        ),
    )

    total = total_balance(accounts, transactions)

    # 50000 + 30000 = 80000
    assert total == 80000, f"Суммарный баланс должен быть 80000, получено {total}"


def test_filter_immutability():
    """Тест 7 (бонус): Проверка, что filter возвращает новую коллекцию"""
    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat1",
            amount=1000,
            ts="2025-01-01T10:00:00",
            note="Test",
        ),
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat2",
            amount=2000,
            ts="2025-01-02T10:00:00",
            note="Test",
        ),
    )

    # Фильтруем и создаём кортеж
    filtered = tuple(filter(lambda t: t.amount > 1500, transactions))

    assert len(filtered) == 1, "Должна быть одна транзакция > 1500"
    assert filtered[0].id == "t2", "Должна быть транзакция t2"
    assert len(transactions) == 2, "Оригинал не должен измениться"

