"""
Функциональные типы данных: Maybe, Either
Лаба №4: Монады для безопасной обработки ошибок.
"""

from dataclasses import dataclass
from typing import Callable, Generic, TypeVar

# Типовые переменные
T = TypeVar("T")
U = TypeVar("U")
L = TypeVar("L")
R = TypeVar("R")


# ===== Maybe =====


@dataclass(frozen=True)
class Maybe(Generic[T]):
    """
    Maybe монада: представляет значение, которое может существовать или нет.
    Используется вместо None для безопасной обработки отсутствующих значений.
    """

    _value: T | None
    _is_nothing: bool

    @staticmethod
    def some(value: T) -> "Maybe[T]":
        """Создаёт Maybe со значением (Some)."""
        return Maybe(_value=value, _is_nothing=False)

    @staticmethod
    def nothing() -> "Maybe[T]":
        """Создаёт Maybe без значения (Nothing)."""
        return Maybe(_value=None, _is_nothing=True)

    def is_nothing(self) -> bool:
        """Проверяет, является ли Maybe пустым."""
        return self._is_nothing

    def is_some(self) -> bool:
        """Проверяет, содержит ли Maybe значение."""
        return not self._is_nothing

    def map(self, func: Callable[[T], U]) -> "Maybe[U]":
        """
        Применяет функцию к значению внутри Maybe.
        Если Maybe пустой (Nothing), возвращает Nothing.

        Args:
            func: Функция для применения

        Returns:
            Maybe с результатом применения функции
        """
        if self._is_nothing:
            return Maybe.nothing()
        try:
            result = func(self._value)
            return Maybe.some(result)
        except Exception:
            return Maybe.nothing()

    def bind(self, func: Callable[[T], "Maybe[U]"]) -> "Maybe[U]":
        """
        Монадическая операция bind (flatMap).
        Применяет функцию, которая сама возвращает Maybe.

        Args:
            func: Функция, возвращающая Maybe

        Returns:
            Maybe результата
        """
        if self._is_nothing:
            return Maybe.nothing()
        try:
            return func(self._value)
        except Exception:
            return Maybe.nothing()

    def get_or_else(self, default: T) -> T:
        """
        Извлекает значение или возвращает значение по умолчанию.

        Args:
            default: Значение по умолчанию

        Returns:
            Значение или default
        """
        return default if self._is_nothing else self._value

    def __repr__(self) -> str:
        if self._is_nothing:
            return "Nothing"
        return f"Some({self._value})"


# Алиасы для удобства
def Some(value: T) -> Maybe[T]:
    """Создаёт Maybe со значением."""
    return Maybe.some(value)


def Nothing() -> Maybe[T]:
    """Создаёт пустой Maybe."""
    return Maybe.nothing()


# ===== Either =====


@dataclass(frozen=True)
class Either(Generic[L, R]):
    """
    Either монада: представляет значение, которое может быть либо Left (ошибка),
    либо Right (успешный результат).

    Используется для явной обработки ошибок без исключений.
    """

    _left: L | None
    _right: R | None
    _is_left: bool

    @staticmethod
    def left(value: L) -> "Either[L, R]":
        """Создаёт Either с ошибкой (Left)."""
        return Either(_left=value, _right=None, _is_left=True)

    @staticmethod
    def right(value: R) -> "Either[L, R]":
        """Создаёт Either с успешным результатом (Right)."""
        return Either(_left=None, _right=value, _is_left=False)

    def is_left(self) -> bool:
        """Проверяет, является ли Either ошибкой (Left)."""
        return self._is_left

    def is_right(self) -> bool:
        """Проверяет, является ли Either успешным результатом (Right)."""
        return not self._is_left

    def map(self, func: Callable[[R], U]) -> "Either[L, U]":
        """
        Применяет функцию к правой части (Right).
        Если Either - Left, возвращает Left без изменений.

        Args:
            func: Функция для применения к Right

        Returns:
            Either с результатом
        """
        if self._is_left:
            return Either.left(self._left)
        try:
            result = func(self._right)
            return Either.right(result)
        except Exception as e:
            return Either.left(str(e))

    def bind(self, func: Callable[[R], "Either[L, U]"]) -> "Either[L, U]":
        """
        Монадическая операция bind (flatMap).
        Применяет функцию, которая сама возвращает Either.

        Args:
            func: Функция, возвращающая Either

        Returns:
            Either результата
        """
        if self._is_left:
            return Either.left(self._left)
        try:
            return func(self._right)
        except Exception as e:
            return Either.left(str(e))

    def get_or_else(self, default: R) -> R:
        """
        Извлекает значение Right или возвращает значение по умолчанию.

        Args:
            default: Значение по умолчанию

        Returns:
            Right значение или default
        """
        return default if self._is_left else self._right

    def left_or_else(self, default: L) -> L:
        """
        Извлекает значение Left или возвращает значение по умолчанию.

        Args:
            default: Значение по умолчанию

        Returns:
            Left значение или default
        """
        return self._left if self._is_left else default

    def __repr__(self) -> str:
        if self._is_left:
            return f"Left({self._left})"
        return f"Right({self._right})"


# Алиасы для удобства
def Left(value: L) -> Either[L, R]:
    """Создаёт Either с ошибкой."""
    return Either.left(value)


def Right(value: R) -> Either[L, R]:
    """Создаёт Either с успешным результатом."""
    return Either.right(value)

