"""
Простые тесты для проверки функциональности приложения.
"""

from finance_manager.core.models import Transaction, Category
from finance_manager.core.logic import (
    add_transaction,
    get_transactions_by_type,
    calculate_total_amount,
    get_transactions_by_category,
    by_category,
    by_date_range,
    by_amount_range,
    flatten_categories,
    sum_expenses_recursive
)


def test_add_transaction():
    """Тест добавления транзакции."""
    # Начальный список пуст
    transactions = ()
    
    # Создаем транзакцию
    transaction = Transaction(
        id=1,
        type='income',
        amount=1000.0,
        category='Зарплата'
    )
    
    # Добавляем транзакцию
    new_transactions = add_transaction(transactions, transaction)
    
    # Проверяем, что транзакция добавлена
    assert len(new_transactions) == 1
    assert new_transactions[0] == transaction
    assert new_transactions[0].amount == 1000.0
    assert new_transactions[0].type == 'income'
    assert new_transactions[0].category == 'Зарплата'
    
    print("[OK] Тест добавления транзакции пройден")


def test_calculate_total_amount():
    """Тест расчета общей суммы."""
    # Создаем тестовые транзакции
    transactions = (
        Transaction(1, 'income', 1000.0, 'Зарплата'),
        Transaction(2, 'expense', 300.0, 'Продукты'),
        Transaction(3, 'income', 500.0, 'Премия'),
        Transaction(4, 'expense', 200.0, 'Транспорт')
    )
    
    # Рассчитываем общую сумму
    total = calculate_total_amount(transactions)
    
    # Ожидаемая сумма: 1000 + 500 - 300 - 200 = 1000
    assert total == 1000.0
    
    print("[OK] Тест расчета общей суммы пройден")


def test_get_transactions_by_type():
    """Тест фильтрации по типу."""
    transactions = (
        Transaction(1, 'income', 1000.0, 'Зарплата'),
        Transaction(2, 'expense', 300.0, 'Продукты'),
        Transaction(3, 'income', 500.0, 'Премия'),
        Transaction(4, 'expense', 200.0, 'Транспорт')
    )
    
    # Фильтруем доходы
    income_transactions = get_transactions_by_type(transactions, 'income')
    assert len(income_transactions) == 2
    assert all(t.type == 'income' for t in income_transactions)
    
    # Фильтруем расходы
    expense_transactions = get_transactions_by_type(transactions, 'expense')
    assert len(expense_transactions) == 2
    assert all(t.type == 'expense' for t in expense_transactions)
    
    print("[OK] Тест фильтрации по типу пройден")


def test_get_transactions_by_category():
    """Тест фильтрации по категории."""
    transactions = (
        Transaction(1, 'income', 1000.0, 'Зарплата'),
        Transaction(2, 'expense', 300.0, 'Продукты'),
        Transaction(3, 'income', 500.0, 'Премия'),
        Transaction(4, 'expense', 200.0, 'Продукты')
    )
    
    # Фильтруем по категории "Продукты"
    food_transactions = get_transactions_by_category(transactions, 'Продукты')
    assert len(food_transactions) == 2
    assert all(t.category == 'Продукты' for t in food_transactions)
    
    print("[OK] Тест фильтрации по категории пройден")


def test_immutability():
    """Тест иммутабельности данных."""
    # Создаем исходный список
    original_transactions = (
        Transaction(1, 'income', 1000.0, 'Зарплата'),
    )
    
    # Добавляем новую транзакцию
    new_transaction = Transaction(2, 'expense', 300.0, 'Продукты')
    updated_transactions = add_transaction(original_transactions, new_transaction)
    
    # Проверяем, что исходный список не изменился
    assert len(original_transactions) == 1
    assert len(updated_transactions) == 2
    
    # Проверяем, что это разные объекты
    assert original_transactions is not updated_transactions
    
    print("[OK] Тест иммутабельности пройден")


# ===== ТЕСТЫ ДЛЯ ЛАБЫ №2 =====

def test_by_category_closure():
    """Тест замыкания-фильтра по категории."""
    # Создаем тестовые транзакции
    transactions = (
        Transaction(1, 'expense', 1000.0, 'food', '2024-01-15'),
        Transaction(2, 'expense', 500.0, 'transport', '2024-01-16'),
        Transaction(3, 'expense', 2000.0, 'food', '2024-01-17'),
        Transaction(4, 'income', 5000.0, 'salary', '2024-01-18'),
    )
    
    # Создаем замыкание-фильтр
    food_filter = by_category('food')
    
    # Применяем фильтр
    filtered = [t for t in transactions if food_filter(t)]
    
    # Проверяем результат
    assert len(filtered) == 2
    assert all(t.category == 'food' for t in filtered)
    assert filtered[0].amount == 1000.0
    assert filtered[1].amount == 2000.0
    
    print("[OK] Тест замыкания-фильтра по категории пройден")


def test_by_date_range_closure():
    """Тест замыкания-фильтра по диапазону дат."""
    # Создаем тестовые транзакции
    transactions = (
        Transaction(1, 'expense', 1000.0, 'food', '2024-01-15'),
        Transaction(2, 'expense', 500.0, 'transport', '2024-01-16'),
        Transaction(3, 'expense', 2000.0, 'food', '2024-01-20'),
        Transaction(4, 'income', 5000.0, 'salary', '2024-01-25'),
    )
    
    # Создаем замыкание-фильтр
    date_filter = by_date_range('2024-01-16', '2024-01-20')
    
    # Применяем фильтр
    filtered = [t for t in transactions if date_filter(t)]
    
    # Проверяем результат
    assert len(filtered) == 2
    assert filtered[0].date == '2024-01-16'
    assert filtered[1].date == '2024-01-20'
    
    print("[OK] Тест замыкания-фильтра по диапазону дат пройден")


def test_by_amount_range_closure():
    """Тест замыкания-фильтра по диапазону сумм."""
    # Создаем тестовые транзакции
    transactions = (
        Transaction(1, 'expense', 1000.0, 'food', '2024-01-15'),
        Transaction(2, 'expense', 500.0, 'transport', '2024-01-16'),
        Transaction(3, 'expense', 2000.0, 'food', '2024-01-17'),
        Transaction(4, 'income', 5000.0, 'salary', '2024-01-18'),
    )
    
    # Создаем замыкание-фильтр
    amount_filter = by_amount_range(500, 2000)
    
    # Применяем фильтр
    filtered = [t for t in transactions if amount_filter(t)]
    
    # Проверяем результат
    assert len(filtered) == 3
    assert all(500 <= t.amount <= 2000 for t in filtered)
    
    print("[OK] Тест замыкания-фильтра по диапазону сумм пройден")


def test_flatten_categories_recursive():
    """Тест рекурсивной функции сплющивания категорий."""
    # Создаем иерархию категорий
    categories = (
        Category('food', 'Питание', None, 'expense'),
        Category('transport', 'Транспорт', None, 'expense'),
        Category('groceries', 'Продукты', 'food', 'expense'),
        Category('restaurants', 'Рестораны', 'food', 'expense'),
        Category('public_transport', 'Общественный транспорт', 'transport', 'expense'),
        Category('taxi', 'Такси', 'transport', 'expense'),
    )
    
    # Тестируем сплющивание категории "Питание"
    flattened = flatten_categories(categories, 'food')
    
    # Проверяем результат
    assert len(flattened) == 3  # food + groceries + restaurants
    category_names = [cat.name for cat in flattened]
    assert 'Питание' in category_names
    assert 'Продукты' in category_names
    assert 'Рестораны' in category_names
    
    # Тестируем сплющивание категории "Транспорт"
    flattened_transport = flatten_categories(categories, 'transport')
    assert len(flattened_transport) == 3  # transport + public_transport + taxi
    
    print("[OK] Тест рекурсивной функции сплющивания категорий пройден")


def test_sum_expenses_recursive():
    """Тест рекурсивной функции суммирования расходов."""
    # Создаем иерархию категорий
    categories = (
        Category('food', 'Питание', None, 'expense'),
        Category('transport', 'Транспорт', None, 'expense'),
        Category('groceries', 'Продукты', 'food', 'expense'),
        Category('restaurants', 'Рестораны', 'food', 'expense'),
        Category('public_transport', 'Общественный транспорт', 'transport', 'expense'),
    )
    
    # Создаем тестовые транзакции
    transactions = (
        Transaction(1, 'expense', 1000.0, 'groceries', '2024-01-15'),
        Transaction(2, 'expense', 500.0, 'restaurants', '2024-01-16'),
        Transaction(3, 'expense', 200.0, 'public_transport', '2024-01-17'),
        Transaction(4, 'income', 5000.0, 'salary', '2024-01-18'),
        Transaction(5, 'expense', 300.0, 'groceries', '2024-01-19'),
    )
    
    # Тестируем суммирование расходов по категории "Питание"
    food_total = sum_expenses_recursive(categories, transactions, 'food')
    assert food_total == 1800.0  # 1000 + 500 + 300
    
    # Тестируем суммирование расходов по категории "Транспорт"
    transport_total = sum_expenses_recursive(categories, transactions, 'transport')
    assert transport_total == 200.0  # 200
    
    # Тестируем суммирование расходов по подкатегории "Продукты"
    groceries_total = sum_expenses_recursive(categories, transactions, 'groceries')
    assert groceries_total == 1300.0  # 1000 + 300
    
    print("[OK] Тест рекурсивной функции суммирования расходов пройден")


def test_closure_composition():
    """Тест композиции замыканий-фильтров."""
    # Создаем тестовые транзакции
    transactions = (
        Transaction(1, 'expense', 1000.0, 'food', '2024-01-15'),
        Transaction(2, 'expense', 500.0, 'food', '2024-01-16'),
        Transaction(3, 'expense', 2000.0, 'transport', '2024-01-17'),
        Transaction(4, 'expense', 1500.0, 'food', '2024-01-20'),
    )
    
    # Создаем несколько фильтров
    food_filter = by_category('food')
    date_filter = by_date_range('2024-01-15', '2024-01-17')
    amount_filter = by_amount_range(500, 1500)
    
    # Применяем фильтры последовательно
    filtered = [t for t in transactions if food_filter(t)]
    filtered = [t for t in filtered if date_filter(t)]
    filtered = [t for t in filtered if amount_filter(t)]
    
    # Проверяем результат
    assert len(filtered) == 2
    assert all(t.category == 'food' for t in filtered)
    assert all('2024-01-15' <= t.date <= '2024-01-17' for t in filtered)
    assert all(500 <= t.amount <= 1500 for t in filtered)
    
    print("[OK] Тест композиции замыканий-фильтров пройден")


if __name__ == '__main__':
    print("Запуск тестов...")
    print()
    
    # Тесты Лабы №1
    test_add_transaction()
    test_calculate_total_amount()
    test_get_transactions_by_type()
    test_get_transactions_by_category()
    test_immutability()
    
    print()
    print("--- Тесты Лабы №2 ---")
    print()
    
    # Тесты Лабы №2
    test_by_category_closure()
    test_by_date_range_closure()
    test_by_amount_range_closure()
    test_flatten_categories_recursive()
    test_sum_expenses_recursive()
    test_closure_composition()
    
    print()
    print("[SUCCESS] Все тесты пройдены успешно!")


