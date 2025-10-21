"""
Доменные модели финансового менеджера.
Все модели иммутабельные (frozen=True).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Account:
    """Счёт (иммутабельный)"""

    id: str
    name: str
    balance: int  # В копейках/тиынах для точности
    currency: str  # KZT, USD, EUR


@dataclass(frozen=True)
class Category:
    """Категория доходов/расходов (иммутабельная, поддерживает иерархию)"""

    id: str
    name: str
    parent_id: str | None  # None для корневых категорий
    type: str  # "income" или "expense"


@dataclass(frozen=True)
class Transaction:
    """Транзакция (иммутабельная)"""

    id: str
    account_id: str
    cat_id: str
    amount: int  # Положительное для дохода, отрицательное для расхода
    ts: str  # ISO формат: "2025-01-15T10:30:00"
    note: str


@dataclass(frozen=True)
class Budget:
    """Бюджет (иммутабельный)"""

    id: str
    cat_id: str
    limit: int  # Лимит в копейках/тиынах
    period: str  # "month" или "week"


@dataclass(frozen=True)
class Event:
    """Событие (иммутабельное)"""

    id: str
    ts: str  # ISO формат
    name: str  # TRANSACTION_ADDED, OVER_BUDGET, BALANCE_ALERT
    payload: dict

