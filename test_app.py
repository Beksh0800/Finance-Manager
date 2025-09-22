"""
Простые тесты для проверки функциональности приложения.
"""

from finance_manager.core.models import Transaction
from finance_manager.core.logic import (
    add_transaction,
    get_transactions_by_type,
    calculate_total_amount,
    get_transactions_by_category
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
    
    print("✅ Тест добавления транзакции пройден")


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
    
    print("✅ Тест расчета общей суммы пройден")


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
    
    print("✅ Тест фильтрации по типу пройден")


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
    
    print("✅ Тест фильтрации по категории пройден")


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
    
    print("✅ Тест иммутабельности пройден")


if __name__ == '__main__':
    print("Запуск тестов...")
    print()
    
    test_add_transaction()
    test_calculate_total_amount()
    test_get_transactions_by_type()
    test_get_transactions_by_category()
    test_immutability()
    
    print()
    print("🎉 Все тесты пройдены успешно!")


