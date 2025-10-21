"""
Мемоизированные функции для дорогих вычислений.
Лаба №3: Кэширование прогнозов расходов.
"""

import time
from functools import lru_cache

from core.domain import Transaction


@lru_cache(maxsize=128)
def forecast_expenses(cat_id: str, trans: tuple[Transaction, ...], periods: int = 3) -> int:
    """
    Прогноз расходов по категории на основе средних за N периодов.
    Функция мемоизирована через @lru_cache.

    Args:
        cat_id: ID категории
        trans: Кортеж всех транзакций (иммутабельный для кэширования)
        periods: Количество месяцев для расчёта среднего

    Returns:
        Прогнозируемая сумма расходов (тиын)
    """
    # Имитация "дорогой" операции
    time.sleep(0.01)  # 10ms задержка для демонстрации эффекта кэша

    # Фильтруем транзакции по категории
    cat_trans = tuple(filter(lambda t: t.cat_id == cat_id and t.amount < 0, trans))

    if not cat_trans:
        return 0

    # Группируем по месяцам
    monthly_expenses = {}
    for t in cat_trans:
        month = t.ts[:7]  # "2025-01"
        if month not in monthly_expenses:
            monthly_expenses[month] = 0
        monthly_expenses[month] += abs(t.amount)

    if not monthly_expenses:
        return 0

    # Берём последние N месяцев
    sorted_months = sorted(monthly_expenses.keys(), reverse=True)[:periods]

    if not sorted_months:
        return 0

    # Вычисляем среднее
    total = sum(monthly_expenses[m] for m in sorted_months)
    avg = total // len(sorted_months)

    return avg


def forecast_expenses_no_cache(
    cat_id: str, trans: tuple[Transaction, ...], periods: int = 3
) -> int:
    """
    Та же функция прогноза, но БЕЗ кэширования (для сравнения).

    Args:
        cat_id: ID категории
        trans: Кортеж всех транзакций
        periods: Количество месяцев для расчёта среднего

    Returns:
        Прогнозируемая сумма расходов (тиын)
    """
    # Имитация "дорогой" операции
    time.sleep(0.01)  # 10ms задержка

    # Фильтруем транзакции по категории
    cat_trans = tuple(filter(lambda t: t.cat_id == cat_id and t.amount < 0, trans))

    if not cat_trans:
        return 0

    # Группируем по месяцам
    monthly_expenses = {}
    for t in cat_trans:
        month = t.ts[:7]
        if month not in monthly_expenses:
            monthly_expenses[month] = 0
        monthly_expenses[month] += abs(t.amount)

    if not monthly_expenses:
        return 0

    # Берём последние N месяцев
    sorted_months = sorted(monthly_expenses.keys(), reverse=True)[:periods]

    if not sorted_months:
        return 0

    # Вычисляем среднее
    total = sum(monthly_expenses[m] for m in sorted_months)
    avg = total // len(sorted_months)

    return avg


def benchmark_forecast(
    cat_id: str, trans: tuple[Transaction, ...], periods: int = 3, iterations: int = 5
) -> dict:
    """
    Бенчмарк производительности кэшированной vs некэшированной функции.

    Args:
        cat_id: ID категории
        trans: Транзакции
        periods: Количество периодов
        iterations: Количество повторных вызовов

    Returns:
        Словарь с результатами бенчмарка
    """
    # Очищаем кэш перед началом
    forecast_expenses.cache_clear()

    # Тест без кэша
    start = time.perf_counter()
    for _ in range(iterations):
        forecast_expenses_no_cache(cat_id, trans, periods)
    time_no_cache = (time.perf_counter() - start) * 1000  # в миллисекундах

    # Тест с кэшем (первый вызов)
    forecast_expenses.cache_clear()
    start = time.perf_counter()
    result_cached = forecast_expenses(cat_id, trans, periods)
    time_first_call = (time.perf_counter() - start) * 1000

    # Тест с кэшем (повторные вызовы)
    start = time.perf_counter()
    for _ in range(iterations - 1):
        forecast_expenses(cat_id, trans, periods)
    time_cached_calls = (time.perf_counter() - start) * 1000

    total_cached = time_first_call + time_cached_calls

    # Получаем статистику кэша
    cache_info = forecast_expenses.cache_info()

    return {
        "time_no_cache_ms": round(time_no_cache, 2),
        "time_cached_ms": round(total_cached, 2),
        "speedup": round(time_no_cache / total_cached, 2) if total_cached > 0 else 0,
        "cache_hits": cache_info.hits,
        "cache_misses": cache_info.misses,
        "cache_size": cache_info.currsize,
        "result": result_cached,
    }


def get_cache_info() -> dict:
    """
    Получение информации о состоянии кэша.

    Returns:
        Словарь с информацией о кэше
    """
    info = forecast_expenses.cache_info()
    return {
        "hits": info.hits,
        "misses": info.misses,
        "maxsize": info.maxsize,
        "currsize": info.currsize,
    }


def clear_cache():
    """Очистка кэша прогнозов."""
    forecast_expenses.cache_clear()

