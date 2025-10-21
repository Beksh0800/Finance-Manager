"""
Тесты для Лабы №4: Функциональные паттерны Maybe/Either
Минимум 5 тестов на проверку функциональности.
"""


from core.domain import Account, Budget, Category, Transaction
from core.ftypes import Either, Left, Maybe, Nothing, Right, Some
from core.transforms import (
    check_budget,
    safe_account_by_id,
    safe_category,
    validate_budget,
    validate_transaction,
)


def test_maybe_some():
    """Тест 1: Проверка Maybe с значением (Some)"""
    value = 42
    maybe = Maybe.some(value)

    assert maybe.is_some() is True
    assert maybe.is_nothing() is False
    assert maybe.get_or_else(0) == value


def test_maybe_nothing():
    """Тест 2: Проверка Maybe без значения (Nothing)"""
    maybe = Maybe.nothing()

    assert maybe.is_some() is False
    assert maybe.is_nothing() is True
    assert maybe.get_or_else(999) == 999


def test_maybe_map():
    """Тест 3: Проверка map для Maybe"""
    maybe = Some(10)

    # Map с успешной функцией
    result = maybe.map(lambda x: x * 2)
    assert result.is_some() is True
    assert result.get_or_else(0) == 20

    # Map на Nothing
    nothing = Nothing()
    result2 = nothing.map(lambda x: x * 2)
    assert result2.is_nothing() is True


def test_maybe_bind():
    """Тест 4: Проверка bind (flatMap) для Maybe"""

    def half_if_even(x: int) -> Maybe[int]:
        if x % 2 == 0:
            return Some(x // 2)
        return Nothing()

    # Bind с чётным числом
    maybe = Some(10)
    result = maybe.bind(half_if_even)
    assert result.is_some() is True
    assert result.get_or_else(0) == 5

    # Bind с нечётным числом
    maybe2 = Some(11)
    result2 = maybe2.bind(half_if_even)
    assert result2.is_nothing() is True

    # Bind на Nothing
    nothing = Nothing()
    result3 = nothing.bind(half_if_even)
    assert result3.is_nothing() is True


def test_either_right():
    """Тест 5: Проверка Either с успешным результатом (Right)"""
    value = "success"
    either = Either.right(value)

    assert either.is_right() is True
    assert either.is_left() is False
    assert either.get_or_else("default") == value


def test_either_left():
    """Тест 6: Проверка Either с ошибкой (Left)"""
    error = "error message"
    either = Either.left(error)

    assert either.is_right() is False
    assert either.is_left() is True
    assert either.get_or_else("default") == "default"
    assert either.left_or_else("no error") == error


def test_either_map():
    """Тест 7: Проверка map для Either"""
    # Map на Right
    right = Right(10)
    result = right.map(lambda x: x * 2)
    assert result.is_right() is True
    assert result.get_or_else(0) == 20

    # Map на Left
    left = Left("error")
    result2 = left.map(lambda x: x * 2)
    assert result2.is_left() is True
    assert result2.left_or_else("") == "error"


def test_either_bind():
    """Тест 8: Проверка bind для Either"""

    def divide_if_nonzero(x: int) -> Either[str, int]:
        if x != 0:
            return Right(100 // x)
        return Left("division by zero")

    # Bind на Right с ненулевым значением
    right = Right(10)
    result = right.bind(divide_if_nonzero)
    assert result.is_right() is True
    assert result.get_or_else(0) == 10

    # Bind на Right с нулевым значением
    right2 = Right(0)
    result2 = right2.bind(divide_if_nonzero)
    assert result2.is_left() is True
    assert result2.left_or_else("") == "division by zero"

    # Bind на Left
    left = Left("error")
    result3 = left.bind(divide_if_nonzero)
    assert result3.is_left() is True
    assert result3.left_or_else("") == "error"


def test_safe_category():
    """Тест 9: Проверка safe_category (Maybe)"""
    categories = (
        Category(id="cat1", name="Food", parent_id=None, type="expense"),
        Category(id="cat2", name="Transport", parent_id=None, type="expense"),
    )

    # Существующая категория
    result = safe_category(categories, "cat1")
    assert result.is_some() is True
    cat = result.get_or_else(None)
    assert cat.name == "Food"

    # Несуществующая категория
    result2 = safe_category(categories, "cat999")
    assert result2.is_nothing() is True


def test_validate_transaction_success():
    """Тест 10: Проверка валидации транзакции (успех)"""
    accounts = (Account(id="acc1", name="Test", balance=100000, currency="KZT"),)

    categories = (Category(id="cat1", name="Food", parent_id=None, type="expense"),)

    transaction = Transaction(
        id="t1",
        account_id="acc1",
        cat_id="cat1",
        amount=-10000,
        ts="2025-01-01T10:00:00",
        note="Test",
    )

    result = validate_transaction(transaction, accounts, categories)

    assert result.is_right() is True
    validated_trans = result.get_or_else(None)
    assert validated_trans.id == "t1"


def test_validate_transaction_invalid_account():
    """Тест 11: Проверка валидации транзакции (несуществующий счёт)"""
    accounts = (Account(id="acc1", name="Test", balance=100000, currency="KZT"),)

    categories = (Category(id="cat1", name="Food", parent_id=None, type="expense"),)

    transaction = Transaction(
        id="t1",
        account_id="acc999",  # Несуществующий счёт
        cat_id="cat1",
        amount=-10000,
        ts="2025-01-01T10:00:00",
        note="Test",
    )

    result = validate_transaction(transaction, accounts, categories)

    assert result.is_left() is True
    error = result.left_or_else({})
    assert error["error"] == "account_not_found"
    assert error["account_id"] == "acc999"


def test_validate_transaction_invalid_category():
    """Тест 12: Проверка валидации транзакции (несуществующая категория)"""
    accounts = (Account(id="acc1", name="Test", balance=100000, currency="KZT"),)

    categories = (Category(id="cat1", name="Food", parent_id=None, type="expense"),)

    transaction = Transaction(
        id="t1",
        account_id="acc1",
        cat_id="cat999",  # Несуществующая категория
        amount=-10000,
        ts="2025-01-01T10:00:00",
        note="Test",
    )

    result = validate_transaction(transaction, accounts, categories)

    assert result.is_left() is True
    error = result.left_or_else({})
    assert error["error"] == "category_not_found"
    assert error["cat_id"] == "cat999"


def test_validate_transaction_zero_amount():
    """Тест 13: Проверка валидации транзакции (нулевая сумма)"""
    accounts = (Account(id="acc1", name="Test", balance=100000, currency="KZT"),)

    categories = (Category(id="cat1", name="Food", parent_id=None, type="expense"),)

    transaction = Transaction(
        id="t1",
        account_id="acc1",
        cat_id="cat1",
        amount=0,  # Нулевая сумма
        ts="2025-01-01T10:00:00",
        note="Test",
    )

    result = validate_transaction(transaction, accounts, categories)

    assert result.is_left() is True
    error = result.left_or_else({})
    assert error["error"] == "invalid_amount"


def test_check_budget_ok():
    """Тест 14: Проверка бюджета (в норме)"""
    budget = Budget(id="b1", cat_id="cat1", limit=1000000, period="month")

    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat1",
            amount=-50000,
            ts="2025-01-15T10:00:00",
            note="Small expense",
        ),
    )

    result = check_budget(budget, transactions)

    assert result.is_right() is True


def test_check_budget_exceeded():
    """Тест 15: Проверка бюджета (превышен)"""
    budget = Budget(id="b1", cat_id="cat1", limit=100000, period="month")

    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat1",
            amount=-150000,  # Больше лимита
            ts="2025-01-15T10:00:00",
            note="Big expense",
        ),
    )

    result = check_budget(budget, transactions)

    assert result.is_left() is True
    error = result.left_or_else({})
    assert error["error"] == "budget_exceeded"
    assert error["spent"] == 150000
    assert error["limit"] == 100000
    assert error["over"] == 50000


def test_safe_account_by_id():
    """Тест 16 (бонус): Проверка safe_account_by_id"""
    accounts = (
        Account(id="acc1", name="Account 1", balance=100000, currency="KZT"),
        Account(id="acc2", name="Account 2", balance=200000, currency="USD"),
    )

    # Существующий счёт
    result = safe_account_by_id(accounts, "acc1")
    assert result.is_some() is True
    acc = result.get_or_else(None)
    assert acc.name == "Account 1"

    # Несуществующий счёт
    result2 = safe_account_by_id(accounts, "acc999")
    assert result2.is_nothing() is True


def test_validate_budget():
    """Тест 17 (бонус): Проверка валидации бюджета"""
    categories = (Category(id="cat1", name="Food", parent_id=None, type="expense"),)

    # Валидный бюджет
    budget = Budget(id="b1", cat_id="cat1", limit=100000, period="month")
    result = validate_budget(budget, categories)
    assert result.is_right() is True

    # Невалидная категория
    budget2 = Budget(id="b2", cat_id="cat999", limit=100000, period="month")
    result2 = validate_budget(budget2, categories)
    assert result2.is_left() is True
    assert result2.left_or_else({})["error"] == "category_not_found"

    # Невалидный лимит
    budget3 = Budget(id="b3", cat_id="cat1", limit=0, period="month")
    result3 = validate_budget(budget3, categories)
    assert result3.is_left() is True
    assert result3.left_or_else({})["error"] == "invalid_limit"

    # Невалидный период
    budget4 = Budget(id="b4", cat_id="cat1", limit=100000, period="year")
    result4 = validate_budget(budget4, categories)
    assert result4.is_left() is True
    assert result4.left_or_else({})["error"] == "invalid_period"

