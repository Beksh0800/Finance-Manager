"""
Логика работы с данными - чистые функции.
Все функции возвращают новые структуры данных (иммутабельность).
"""

from typing import List, Tuple, Callable
from .models import Transaction, Category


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


# ===== ЗАМЫКАНИЯ-ФИЛЬТРЫ (Лаба №2) =====

def by_category(cat_id: str) -> Callable[[Transaction], bool]:
    """
    Замыкание-фильтр для транзакций по ID категории.
    
    Args:
        cat_id: ID категории для фильтрации
        
    Returns:
        Функция-фильтр, которая принимает транзакцию и возвращает bool
    """
    def filter_func(transaction: Transaction) -> bool:
        return transaction.category == cat_id
    return filter_func


def by_date_range(start: str, end: str) -> Callable[[Transaction], bool]:
    """
    Замыкание-фильтр для транзакций по диапазону дат.
    
    Args:
        start: Начальная дата в формате YYYY-MM-DD
        end: Конечная дата в формате YYYY-MM-DD
        
    Returns:
        Функция-фильтр, которая принимает транзакцию и возвращает bool
    """
    def filter_func(transaction: Transaction) -> bool:
        if not transaction.date:
            return False
        return start <= transaction.date <= end
    return filter_func


def by_amount_range(min_amount: int, max_amount: int) -> Callable[[Transaction], bool]:
    """
    Замыкание-фильтр для транзакций по диапазону сумм.
    
    Args:
        min_amount: Минимальная сумма
        max_amount: Максимальная сумма
        
    Returns:
        Функция-фильтр, которая принимает транзакцию и возвращает bool
    """
    def filter_func(transaction: Transaction) -> bool:
        return min_amount <= transaction.amount <= max_amount
    return filter_func


# ===== РЕКУРСИВНЫЕ ФУНКЦИИ (Лаба №2) =====

def flatten_categories(cats: Tuple[Category, ...], root: str) -> Tuple[Category, ...]:
    """
    Рекурсивно "сплющивает" иерархию категорий, начиная с корневой.
    
    Args:
        cats: Кортеж всех категорий
        root: ID корневой категории
        
    Returns:
        Кортеж всех подкатегорий (включая корневую)
    """
    def find_children(parent_id: str) -> Tuple[Category, ...]:
        """Рекурсивно находит всех детей категории."""
        children = tuple(cat for cat in cats if cat.parent_id == parent_id)
        result = children
        
        for child in children:
            result += find_children(child.id)
        
        return result
    
    # Находим корневую категорию
    root_cat = next((cat for cat in cats if cat.id == root), None)
    if not root_cat:
        return ()
    
    # Возвращаем корневую + всех её детей
    return (root_cat,) + find_children(root)


def sum_expenses_recursive(cats: Tuple[Category, ...], trans: Tuple[Transaction, ...], root_id: str) -> int:
    """
    Рекурсивно суммирует расходы по иерархии категорий.
    
    Args:
        cats: Кортеж всех категорий
        trans: Кортеж всех транзакций
        root_id: ID корневой категории
        
    Returns:
        Сумма расходов по категории и всем её подкатегориям
    """
    def sum_for_category(category_id: str) -> int:
        """Рекурсивно суммирует расходы для категории и её детей."""
        # Сумма расходов по текущей категории
        category_expenses = sum(
            t.amount for t in trans 
            if t.category == category_id and t.type == 'expense'
        )
        
        # Находим детей и рекурсивно суммируем их расходы
        children = tuple(cat for cat in cats if cat.parent_id == category_id)
        children_expenses = sum(sum_for_category(child.id) for child in children)
        
        return category_expenses + children_expenses
    
    return sum_for_category(root_id)

