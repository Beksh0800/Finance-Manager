"""
Рекурсивные функции для работы с иерархическими данными.
Лаба №2: Рекурсия для обхода дерева категорий.
"""

from core.domain import Category, Transaction


def flatten_categories(cats: tuple[Category, ...], root_id: str | None) -> tuple[Category, ...]:
    """
    Рекурсивный обход дерева категорий.
    Возвращает текущую категорию и всех её потомков (рекурсивно).

    Args:
        cats: Все категории
        root_id: ID корневой категории (None для корневых)

    Returns:
        Кортеж категорий (корень + все потомки)
    """
    # Базовый случай: находим категорию с указанным parent_id
    current_level = tuple(filter(lambda c: c.parent_id == root_id, cats))

    if not current_level:
        return ()

    # Рекурсивный случай: для каждой категории находим её потомков
    def get_subtree(cat: Category) -> tuple[Category, ...]:
        children = flatten_categories(cats, cat.id)
        return (cat,) + children

    # Применяем рекурсию к каждой категории текущего уровня
    result = ()
    for cat in current_level:
        result = result + get_subtree(cat)

    return result


def sum_expenses_recursive(
    cats: tuple[Category, ...], trans: tuple[Transaction, ...], root_id: str
) -> int:
    """
    Рекурсивный подсчёт расходов по категории и всем её подкатегориям.

    Args:
        cats: Все категории
        trans: Все транзакции
        root_id: ID корневой категории

    Returns:
        Сумма расходов (отрицательных транзакций) по категории и подкатегориям
    """
    # Получаем все категории дерева (корень + потомки)
    all_cats = flatten_categories(cats, None)
    root_cat = next((c for c in all_cats if c.id == root_id), None)

    if not root_cat:
        return 0

    # Получаем все категории в поддереве
    subtree = flatten_categories(cats, root_cat.parent_id)
    subtree_ids = set(
        c.id for c in subtree if c.id == root_id or _is_descendant(cats, c.id, root_id)
    )

    # Фильтруем транзакции по категориям поддерева
    relevant_trans = filter(lambda t: t.cat_id in subtree_ids, trans)

    # Суммируем только расходы (отрицательные суммы)
    expenses = filter(lambda t: t.amount < 0, relevant_trans)

    # Используем рекурсию через sum
    return abs(sum(t.amount for t in expenses))


def _is_descendant(cats: tuple[Category, ...], cat_id: str, ancestor_id: str) -> bool:
    """
    Вспомогательная рекурсивная функция: проверяет, является ли cat_id потомком ancestor_id.
    """
    if cat_id == ancestor_id:
        return True

    cat = next((c for c in cats if c.id == cat_id), None)
    if not cat or not cat.parent_id:
        return False

    # Рекурсивно проверяем родителя
    return _is_descendant(cats, cat.parent_id, ancestor_id)


def count_categories_recursive(cats: tuple[Category, ...], root_id: str | None) -> int:
    """
    Рекурсивный подсчёт количества категорий в дереве.

    Args:
        cats: Все категории
        root_id: ID корневой категории (None для корневых)

    Returns:
        Количество категорий в (под)дереве
    """
    # Базовый случай
    current_level = tuple(filter(lambda c: c.parent_id == root_id, cats))

    if not current_level:
        return 0

    # Рекурсивный случай: считаем текущий уровень + потомков
    def count_with_children(cat: Category) -> int:
        return 1 + count_categories_recursive(cats, cat.id)

    # Суммируем через рекурсию
    return sum(count_with_children(cat) for cat in current_level)


def get_category_depth(cats: tuple[Category, ...], cat_id: str) -> int:
    """
    Рекурсивный расчёт глубины категории в дереве.

    Args:
        cats: Все категории
        cat_id: ID категории

    Returns:
        Глубина (0 для корневых, 1 для первого уровня и т.д.)
    """
    cat = next((c for c in cats if c.id == cat_id), None)

    if not cat:
        return 0

    # Базовый случай: корневая категория
    if cat.parent_id is None:
        return 0

    # Рекурсивный случай: глубина = 1 + глубина родителя
    return 1 + get_category_depth(cats, cat.parent_id)

