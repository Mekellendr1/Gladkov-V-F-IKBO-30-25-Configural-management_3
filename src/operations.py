"""Арифметические операции языка конфигураций.

По одной функции на операцию; диспетчеризация идёт через словарь
уровня модуля вместо цепочек if. Ошибки области определения и
переполнение сообщаются как ValueError, чтобы вычислитель мог
превратить их в LanguageLevelError с информацией о позиции.
"""

import math

from src.constants import (
    MAX_SAFE_RESULT,
    OPERATOR_ADD,
    OPERATOR_MOD,
    OPERATOR_POW,
    ZERO,
)


def add(left: float, right: float) -> float:
    """Возвращает сумму двух операндов с плавающей точкой.

    Raises:
        ValueError: если результат выходит за безопасный диапазон.
    """
    result = left + right
    if math.isinf(result) or abs(result) > MAX_SAFE_RESULT:
        raise ValueError("addition overflows")
    return result


def mod(left: float, right: float) -> float:
    """Возвращает math.fmod операндов (знак следует за делимым).

    Raises:
        ValueError: если делитель равен нулю.
    """
    if right == ZERO:
        raise ValueError("modulo by zero")
    result = math.fmod(left, right)
    if math.isnan(result):
        raise ValueError("modulo produced NaN")
    return result


def power(base: float, exponent: float) -> float:
    """Возвращает math.pow операндов.

    Raises:
        ValueError: при ошибках области определения (отрицательное
            основание с дробным показателем) и при переполнении
            за пределами безопасного диапазона.
    """
    try:
        result = math.pow(base, exponent)
    except OverflowError as exc:
        raise ValueError("power overflows") from exc
    if math.isnan(result):
        raise ValueError("power produced a domain error")
    if math.isinf(result) or abs(result) > MAX_SAFE_RESULT:
        raise ValueError("power overflows")
    return result


OPERATIONS = {
    OPERATOR_ADD: add,
    OPERATOR_MOD: mod,
    OPERATOR_POW: power,
}


def apply_operation(operator: str, left: float, right: float) -> float:
    """Передаёт вызов бинарной функции, зарегистрированной для оператора.

    Raises:
        KeyError: если имя оператора не зарегистрировано.
    """
    function = OPERATIONS[operator]
    return function(left, right)
