"""
Логика работы с данными - чистые функции.
Все функции возвращают новые структуры данных (иммутабельность).
"""

from typing import List, Tuple
from .models import Transaction


def add_transaction(transactions: Tuple[Transaction, ...], transaction: Transaction) -> Tuple[Transaction, ...]:
    """
    Добавляет новую транзакцию к списку существующих.
    
    Args:
        transactions: Существующий список транзакций
        transaction: Новая транзакция для добавления
        
    Returns:
        Новый кортеж транзакций с добавленной транзакцией
    """
    return transactions + (transaction,)


def get_transactions_by_type(transactions: Tuple[Transaction, ...], transaction_type: str) -> Tuple[Transaction, ...]:
    """
    Фильтрует транзакции по типу (доход/расход).
    
    Args:
        transactions: Список транзакций
        transaction_type: Тип транзакции ('income' или 'expense')
        
    Returns:
        Отфильтрованный кортеж транзакций
    """
    return tuple(t for t in transactions if t.type == transaction_type)


def calculate_total_amount(transactions: Tuple[Transaction, ...]) -> float:
    """
    Вычисляет общую сумму транзакций.
    
    Args:
        transactions: Список транзакций
        
    Returns:
        Общая сумма (доходы положительные, расходы отрицательные)
    """
    total = 0.0
    for transaction in transactions:
        if transaction.type == 'income':
            total += transaction.amount
        else:  # expense
            total -= transaction.amount
    return total


def get_transactions_by_category(transactions: Tuple[Transaction, ...], category: str) -> Tuple[Transaction, ...]:
    """
    Фильтрует транзакции по категории.
    
    Args:
        transactions: Список транзакций
        category: Категория для фильтрации
        
    Returns:
        Отфильтрованный кортеж транзакций
    """
    return tuple(t for t in transactions if t.category == category)

