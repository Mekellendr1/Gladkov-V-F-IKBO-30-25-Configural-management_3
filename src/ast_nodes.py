"""Типы данных промежуточного представления программы.

Трансформер строит эти узлы из дерева разбора: литеральные
значения (числа и массивы) плюс невычисленные узлы выражений,
которые вычислитель разрешает на более позднем этапе.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class NumberValue:
    """Обычный литерал float."""

    value: float


@dataclass(frozen=True)
class ArrayValue:
    """Литерал массива с сохранением вложенных значений."""

    items: tuple = field(default_factory=tuple)


@dataclass(frozen=True)
class NameRef:
    """Ссылка на константу, объявленную ранее."""

    name: str


@dataclass(frozen=True)
class ExpressionNode:
    """Невычисленный узел префиксного бинарного выражения."""

    operator: str
    left: object
    right: object


@dataclass(frozen=True)
class Declaration:
    """Один оператор программы вида ``NAME: value``."""

    name: str
    value: object
    line: int = 1
    column: int = 1
