"""
Чистые функции для работы с финансовыми данными.
Все функции иммутабельные - возвращают новые коллекции.
"""

import json
from functools import reduce
from typing import Callable

from core.domain import Account, Budget, Category, Transaction


def load_seed(
    path: str,
) -> tuple[tuple[Account, ...], tuple[Category, ...], tuple[Transaction, ...], tuple[Budget, ...]]:
    """
    Загрузка seed данных из JSON файла.
    Возвращает иммутабельные кортежи всех сущностей.
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Используем map для преобразования словарей в иммутабельные объекты
    accounts = tuple(map(lambda a: Account(**a), data["accounts"]))
    categories = tuple(map(lambda c: Category(**c), data["categories"]))
    transactions = tuple(map(lambda t: Transaction(**t), data["transactions"]))
    budgets = tuple(map(lambda b: Budget(**b), data["budgets"]))

    return accounts, categories, transactions, budgets


def add_transaction(trans: tuple[Transaction, ...], t: Transaction) -> tuple[Transaction, ...]:
    """
    Добавление транзакции.
    Возвращает новый кортеж с добавленной транзакцией.
    """
    return trans + (t,)


def update_budget(budgets: tuple[Budget, ...], bid: str, new_limit: int) -> tuple[Budget, ...]:
    """
    Обновление лимита бюджета.
    Возвращает новый кортеж с обновлённым бюджетом (иммутабельно).
    """

    def update_if_match(b: Budget) -> Budget:
        if b.id == bid:
            # Создаём новый Budget с обновлённым лимитом
            return Budget(id=b.id, cat_id=b.cat_id, limit=new_limit, period=b.period)
        return b

    return tuple(map(update_if_match, budgets))


def account_balance(trans: tuple[Transaction, ...], acc_id: str) -> int:
    """
    Расчёт баланса счёта через reduce.
    Суммирует все транзакции по указанному счёту.
    """
    # Фильтруем транзакции по счёту
    account_trans = filter(lambda t: t.account_id == acc_id, trans)

    # Суммируем через reduce
    return reduce(lambda acc, t: acc + t.amount, account_trans, 0)


def total_balance(accounts: tuple[Account, ...], trans: tuple[Transaction, ...]) -> int:
    """
    Суммарный баланс всех счётов (в базовой валюте).
    Использует map для расчёта баланса каждого счёта и reduce для суммирования.
    """
    # Для каждого счёта рассчитываем баланс через map
    balances = map(lambda acc: account_balance(trans, acc.id), accounts)

    # Суммируем через reduce
    return reduce(lambda acc, bal: acc + bal, balances, 0)


def filter_transactions(
    trans: tuple[Transaction, ...], predicate: Callable[[Transaction], bool]
) -> tuple[Transaction, ...]:
    """
    Фильтрация транзакций по предикату.
    Возвращает новый кортеж отфильтрованных транзакций.
    """
    return tuple(filter(predicate, trans))


def count_by_type(items: tuple) -> int:
    """
    Подсчёт количества элементов через len.
    """
    return len(items)


# ===== Лаба №2: Замыкания-фильтры =====


def by_category(cat_id: str) -> Callable[[Transaction], bool]:
    """
    Замыкание: создаёт фильтр по категории.

    Args:
        cat_id: ID категории

    Returns:
        Функция-предикат для фильтрации транзакций
    """

    def predicate(t: Transaction) -> bool:
        return t.cat_id == cat_id

    return predicate


def by_date_range(start: str, end: str) -> Callable[[Transaction], bool]:
    """
    Замыкание: создаёт фильтр по диапазону дат.

    Args:
        start: Начальная дата (ISO формат)
        end: Конечная дата (ISO формат)

    Returns:
        Функция-предикат для фильтрации транзакций
    """

    def predicate(t: Transaction) -> bool:
        return start <= t.ts <= end

    return predicate


def by_amount_range(min_amt: int, max_amt: int) -> Callable[[Transaction], bool]:
    """
    Замыкание: создаёт фильтр по диапазону сумм.

    Args:
        min_amt: Минимальная сумма (в тиынах)
        max_amt: Максимальная сумма (в тиынах)

    Returns:
        Функция-предикат для фильтрации транзакций
    """

    def predicate(t: Transaction) -> bool:
        return min_amt <= abs(t.amount) <= max_amt

    return predicate


def by_account(acc_id: str) -> Callable[[Transaction], bool]:
    """
    Замыкание: создаёт фильтр по счёту.

    Args:
        acc_id: ID счёта

    Returns:
        Функция-предикат для фильтрации транзакций
    """

    def predicate(t: Transaction) -> bool:
        return t.account_id == acc_id

    return predicate


def by_type(transaction_type: str) -> Callable[[Transaction], bool]:
    """
    Замыкание: создаёт фильтр по типу транзакции (доход/расход).

    Args:
        transaction_type: "income" или "expense"

    Returns:
        Функция-предикат для фильтрации транзакций
    """

    def predicate(t: Transaction) -> bool:
        if transaction_type == "income":
            return t.amount > 0
        elif transaction_type == "expense":
            return t.amount < 0
        return True

    return predicate


def combine_filters(*filters: Callable[[Transaction], bool]) -> Callable[[Transaction], bool]:
    """
    Комбинация нескольких фильтров (AND логика).

    Args:
        *filters: Функции-предикаты

    Returns:
        Функция-предикат, которая возвращает True если все фильтры вернули True
    """

    def combined_predicate(t: Transaction) -> bool:
        return all(f(t) for f in filters)

    return combined_predicate


# ===== Лаба №4: Безопасные функции с Maybe/Either =====


def safe_category(cats: tuple[Category, ...], cat_id: str):
    """
    Безопасный поиск категории через Maybe.

    Args:
        cats: Все категории
        cat_id: ID категории

    Returns:
        Maybe[Category]: Some(category) если найдена, Nothing() если нет
    """
    from core.ftypes import Maybe

    for cat in cats:
        if cat.id == cat_id:
            return Maybe.some(cat)

    return Maybe.nothing()


def validate_transaction(t: Transaction, accs: tuple[Account, ...], cats: tuple[Category, ...]):
    """
    Валидация транзакции через Either.
    Проверяет существование счёта и категории.

    Args:
        t: Транзакция для валидации
        accs: Все счета
        cats: Все категории

    Returns:
        Either[dict, Transaction]: Left(error) если ошибка, Right(transaction) если OK
    """
    from core.ftypes import Either

    # Проверяем счёт
    account_exists = any(a.id == t.account_id for a in accs)
    if not account_exists:
        return Either.left({"error": "account_not_found", "account_id": t.account_id})

    # Проверяем категорию
    category_exists = any(c.id == t.cat_id for c in cats)
    if not category_exists:
        return Either.left({"error": "category_not_found", "cat_id": t.cat_id})

    # Проверяем корректность суммы
    if t.amount == 0:
        return Either.left({"error": "invalid_amount", "amount": t.amount})

    # Всё OK
    return Either.right(t)


def check_budget(b: Budget, trans: tuple[Transaction, ...]):
    """
    Проверка бюджета на превышение через Either.

    Args:
        b: Бюджет
        trans: Транзакции

    Returns:
        Either[dict, Budget]: Left(warning) если превышен, Right(budget) если OK
    """
    from core.ftypes import Either

    # Фильтруем транзакции по категории бюджета
    cat_trans = tuple(filter(lambda t: t.cat_id == b.cat_id and t.amount < 0, trans))

    if not cat_trans:
        return Either.right(b)

    # Группируем по периодам
    if b.period == "month":
        # Группируем по месяцам
        monthly_expenses = {}
        for t in cat_trans:
            month = t.ts[:7]  # "2025-01"
            if month not in monthly_expenses:
                monthly_expenses[month] = 0
            monthly_expenses[month] += abs(t.amount)

        # Проверяем последний месяц
        if monthly_expenses:
            last_month = max(monthly_expenses.keys())
            spent = monthly_expenses[last_month]

            if spent > b.limit:
                over_amount = spent - b.limit
                return Either.left(
                    {
                        "error": "budget_exceeded",
                        "budget_id": b.id,
                        "limit": b.limit,
                        "spent": spent,
                        "over": over_amount,
                        "percentage": int((spent / b.limit) * 100),
                    }
                )

    return Either.right(b)


def safe_account_by_id(accs: tuple[Account, ...], acc_id: str):
    """
    Безопасный поиск счёта через Maybe.

    Args:
        accs: Все счета
        acc_id: ID счёта

    Returns:
        Maybe[Account]: Some(account) если найден, Nothing() если нет
    """
    from core.ftypes import Maybe

    for acc in accs:
        if acc.id == acc_id:
            return Maybe.some(acc)

    return Maybe.nothing()


def validate_budget(b: Budget, cats: tuple[Category, ...]):
    """
    Валидация бюджета через Either.

    Args:
        b: Бюджет
        cats: Категории

    Returns:
        Either[dict, Budget]: Left(error) если невалиден, Right(budget) если OK
    """
    from core.ftypes import Either

    # Проверяем категорию
    if not any(c.id == b.cat_id for c in cats):
        return Either.left({"error": "category_not_found", "cat_id": b.cat_id})

    # Проверяем лимит
    if b.limit <= 0:
        return Either.left({"error": "invalid_limit", "limit": b.limit})

    # Проверяем период
    if b.period not in ["month", "week"]:
        return Either.left({"error": "invalid_period", "period": b.period})

    return Either.right(b)
