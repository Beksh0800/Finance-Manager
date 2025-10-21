"""
Тесты для Лабы №3: Продвинутая рекурсия + мемоизация
Минимум 5 тестов на проверку функциональности.
"""

import time

from core.domain import Transaction
from core.memo import (
    benchmark_forecast,
    clear_cache,
    forecast_expenses,
    get_cache_info,
)


def test_forecast_expenses_correctness():
    """Тест 1: Проверка корректности прогноза расходов"""
    transactions = (
        # Январь: 1000 + 2000 = 3000 тенге
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat_food",
            amount=-100000,
            ts="2025-01-15T10:00:00",
            note="Test",
        ),
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat_food",
            amount=-200000,
            ts="2025-01-20T10:00:00",
            note="Test",
        ),
        # Февраль: 1500 тенге
        Transaction(
            id="t3",
            account_id="acc1",
            cat_id="cat_food",
            amount=-150000,
            ts="2025-02-15T10:00:00",
            note="Test",
        ),
        # Март: 2500 тенге
        Transaction(
            id="t4",
            account_id="acc1",
            cat_id="cat_food",
            amount=-250000,
            ts="2025-03-15T10:00:00",
            note="Test",
        ),
    )

    clear_cache()

    # Прогноз за последние 3 месяца: (3000 + 1500 + 2500) / 3 = 2333 тенге
    forecast = forecast_expenses("cat_food", transactions, 3)

    # Проверяем, что прогноз близок к среднему
    expected = (300000 + 150000 + 250000) // 3
    assert forecast == expected, f"Ожидалось {expected}, получено {forecast}"


def test_forecast_no_transactions():
    """Тест 2: Проверка прогноза для категории без транзакций"""
    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat_food",
            amount=-100000,
            ts="2025-01-15T10:00:00",
            note="Test",
        ),
    )

    clear_cache()

    # Прогноз для категории без транзакций
    forecast = forecast_expenses("cat_nonexistent", transactions, 3)
    assert forecast == 0, "Прогноз для несуществующей категории должен быть 0"


def test_cache_performance():
    """Тест 3: Проверка, что кэш ускоряет повторные вызовы"""
    transactions = tuple(
        Transaction(
            id=f"t{i}",
            account_id="acc1",
            cat_id="cat_food",
            amount=-100000,
            ts=f"2025-0{i % 3 + 1}-15T10:00:00",
            note="Test",
        )
        for i in range(10)
    )

    clear_cache()

    # Первый вызов (без кэша)
    start = time.perf_counter()
    result1 = forecast_expenses("cat_food", transactions, 3)
    time_first = time.perf_counter() - start

    # Второй вызов (с кэшем)
    start = time.perf_counter()
    result2 = forecast_expenses("cat_food", transactions, 3)
    time_cached = time.perf_counter() - start

    # Результаты должны совпадать
    assert result1 == result2, "Результаты должны быть одинаковыми"

    # Кэшированный вызов должен быть быстрее
    assert time_cached < time_first, "Кэшированный вызов должен быть быстрее"


def test_cache_immutability():
    """Тест 4: Проверка иммутабельности ключа кэша"""
    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat_food",
            amount=-100000,
            ts="2025-01-15T10:00:00",
            note="Test",
        ),
    )

    clear_cache()

    # Первый вызов
    forecast_expenses("cat_food", transactions, 3)

    # Проверяем, что кэш работает
    cache_info = get_cache_info()
    assert cache_info["currsize"] == 1, "В кэше должна быть одна запись"
    assert cache_info["hits"] == 0, "Попаданий в кэш еще не должно быть"

    # Второй вызов с теми же параметрами
    forecast_expenses("cat_food", transactions, 3)

    # Проверяем попадание в кэш
    cache_info = get_cache_info()
    assert cache_info["hits"] == 1, "Должно быть одно попадание в кэш"


def test_different_periods():
    """Тест 5: Проверка прогнозов с разными периодами"""
    transactions = (
        # Январь: 100
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat_food",
            amount=-10000,
            ts="2025-01-15T10:00:00",
            note="Test",
        ),
        # Февраль: 200
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat_food",
            amount=-20000,
            ts="2025-02-15T10:00:00",
            note="Test",
        ),
        # Март: 300
        Transaction(
            id="t3",
            account_id="acc1",
            cat_id="cat_food",
            amount=-30000,
            ts="2025-03-15T10:00:00",
            note="Test",
        ),
        # Апрель: 400
        Transaction(
            id="t4",
            account_id="acc1",
            cat_id="cat_food",
            amount=-40000,
            ts="2025-04-15T10:00:00",
            note="Test",
        ),
    )

    clear_cache()

    # Прогноз за 1 месяц (последний): 400
    forecast_1 = forecast_expenses("cat_food", transactions, 1)
    assert forecast_1 == 40000, f"Прогноз за 1 месяц должен быть 40000, получено {forecast_1}"

    # Прогноз за 2 месяца: (300 + 400) / 2 = 350
    forecast_2 = forecast_expenses("cat_food", transactions, 2)
    expected_2 = (30000 + 40000) // 2
    assert (
        forecast_2 == expected_2
    ), f"Прогноз за 2 месяца должен быть {expected_2}, получено {forecast_2}"

    # Прогноз за 3 месяца: (200 + 300 + 400) / 3 = 300
    forecast_3 = forecast_expenses("cat_food", transactions, 3)
    expected_3 = (20000 + 30000 + 40000) // 3
    assert (
        forecast_3 == expected_3
    ), f"Прогноз за 3 месяца должен быть {expected_3}, получено {forecast_3}"


def test_cache_clear():
    """Тест 6 (бонус): Проверка очистки кэша"""
    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat_food",
            amount=-100000,
            ts="2025-01-15T10:00:00",
            note="Test",
        ),
    )

    # Очищаем кэш и делаем вызов
    clear_cache()
    forecast_expenses("cat_food", transactions, 3)

    cache_info = get_cache_info()
    assert cache_info["currsize"] > 0, "Кэш должен быть не пустым"

    # Очищаем кэш
    clear_cache()

    cache_info = get_cache_info()
    assert cache_info["currsize"] == 0, "После очистки кэш должен быть пустым"
    assert cache_info["hits"] == 0, "После очистки hits должен быть 0"
    assert cache_info["misses"] == 0, "После очистки misses должен быть 0"


def test_benchmark_forecast():
    """Тест 7 (бонус): Проверка функции бенчмарка"""
    transactions = (
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat_food",
            amount=-100000,
            ts="2025-01-15T10:00:00",
            note="Test",
        ),
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat_food",
            amount=-150000,
            ts="2025-02-15T10:00:00",
            note="Test",
        ),
    )

    # Запускаем бенчмарк
    result = benchmark_forecast("cat_food", transactions, 2, iterations=3)

    # Проверяем, что все поля присутствуют
    assert "time_no_cache_ms" in result
    assert "time_cached_ms" in result
    assert "speedup" in result
    assert "cache_hits" in result
    assert "cache_misses" in result
    assert "result" in result

    # Проверяем, что кэш быстрее
    assert result["time_cached_ms"] < result["time_no_cache_ms"]
    assert result["speedup"] > 1.0

    # Проверяем логику кэша
    assert result["cache_misses"] == 1, "Должен быть 1 промах (первый вызов)"
    assert result["cache_hits"] >= 2, "Должно быть минимум 2 попадания"


def test_forecast_ignores_income():
    """Тест 8 (бонус): Проверка, что прогноз игнорирует доходы"""
    transactions = (
        # Расход
        Transaction(
            id="t1",
            account_id="acc1",
            cat_id="cat_food",
            amount=-100000,
            ts="2025-01-15T10:00:00",
            note="Expense",
        ),
        # Доход (положительная сумма)
        Transaction(
            id="t2",
            account_id="acc1",
            cat_id="cat_food",
            amount=500000,
            ts="2025-01-20T10:00:00",
            note="Income",
        ),
    )

    clear_cache()

    # Прогноз должен учитывать только расходы
    forecast = forecast_expenses("cat_food", transactions, 1)
    assert forecast == 100000, f"Прогноз должен быть 100000 (только расходы), получено {forecast}"

