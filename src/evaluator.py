"""Семантическое вычисление преобразованных программ.

Обходит объявления в порядке исходника, ведёт окружение констант,
проверяет повторные и неизвестные имена, а также типы операндов,
и свёртывает вложенные префиксные выражения через таблицу
диспетчеризации операций. Арифметические ошибки становятся
LanguageLevelError с данными о позиции.
"""

from src.ast_nodes import (
    ArrayValue,
    Declaration,
    ExpressionNode,
    NameRef,
    NumberValue,
)
from src.errors import LanguageLevelError
from src.operations import apply_operation


def _error(message: str, decl: Declaration) -> LanguageLevelError:
    """Создаёт семантическую ошибку с указанием на место объявления."""
    return LanguageLevelError(message, decl.line, decl.column,
                              decl.name)


def _number_of(value, decl: Declaration) -> float:
    """Возвращает float, хранящийся в узле числа.

    Raises:
        LanguageLevelError: для массивов или любых нечисловых
            значений, используемых как арифметический операнд.
    """
    if isinstance(value, NumberValue):
        return value.value
    raise _error("arithmetic needs numbers, got an array", decl)


def _resolve_operand(operand, env: dict,
                     decl: Declaration) -> float:
    """Сводит один операнд выражения к значению float."""
    if isinstance(operand, ExpressionNode):
        return _eval_expression(operand, env, decl)
    if isinstance(operand, NameRef):
        if operand.name not in env:
            message = f"unknown constant '{operand.name}'"
            raise _error(message, decl)
        return _number_of(env[operand.name], decl)
    return _number_of(operand, decl)


def _eval_expression(node: ExpressionNode, env: dict,
                     decl: Declaration) -> float:
    """Рекурсивно вычисляет префиксное бинарное выражение.

    Raises:
        LanguageLevelError: при неизвестных операторах или
            арифметических ошибках области определения.
    """
    left = _resolve_operand(node.left, env, decl)
    right = _resolve_operand(node.right, env, decl)
    try:
        return apply_operation(node.operator, left, right)
    except KeyError as exc:
        raise _error(f"unknown operator {exc}", decl) from exc
    except ValueError as exc:
        raise _error(str(exc), decl) from exc


def _eval_value(value, env: dict, decl: Declaration):
    """Вычисляет часть значения объявления."""
    if isinstance(value, ExpressionNode):
        return NumberValue(_eval_expression(value, env, decl))
    if isinstance(value, ArrayValue):
        items = tuple(
            _eval_value(item, env, decl) for item in value.items
        )
        return ArrayValue(items)
    return value


def _check_declaration(decl: Declaration, env: dict) -> None:
    """Отклоняет повторные имена констант до их вычисления."""
    if decl.name in env:
        raise _error(
            f"constant '{decl.name}' is already declared", decl
        )


def evaluate_program(declarations):
    """Вычисляет объявления и возвращает готовую программу.

    Args:
        declarations: список узлов Declaration от трансформера.

    Returns:
        Список объектов Declaration, значения которых содержат
        только числа и (возможно вложенные) массивы, в порядке
        исходника.

    Raises:
        LanguageLevelError: при повторных именах, неизвестных
            константах, нарушениях типов или арифметических ошибках.
    """
    env: dict = {}
    result = []
    for decl in declarations:
        _check_declaration(decl, env)
        value = _eval_value(decl.value, env, decl)
        env[decl.name] = value
        result.append(Declaration(decl.name, value))
    return result
