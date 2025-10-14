"""
Модели данных для финансового менеджера.
Все модели иммутабельные (frozen=True).
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class Category:
    """Модель категории с иерархией."""
    id: str
    name: str
    parent_id: Optional[str] = None
    type: str = 'expense'  # 'income' / 'expense'


@dataclass(frozen=True)
class Transaction:
    """Модель транзакции (доход/расход)."""
    id: int
    type: str  # 'income' / 'expense'
    amount: float
    category: str
    date: str = ''  # Дата в формате YYYY-MM-DD

