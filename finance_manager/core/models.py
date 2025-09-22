"""
Модели данных для финансового менеджера.
Все модели иммутабельные (frozen=True).
"""

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class Transaction:
    """Модель транзакции (доход/расход)."""
    id: int
    type: str  # 'income' / 'expense'
    amount: float
    category: str

