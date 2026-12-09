"""Arithmetic operations of the config language.

One function per operation; dispatch happens through a module-level
dictionary instead of if-chains. Domain errors and overflow are
reported as ValueError so the evaluator can turn them into
LanguageLevelError with position information.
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
    """Return the floating point sum of the two operands.

    Raises:
        ValueError: when the result leaves the safe numeric range.
    """
    result = left + right
    if math.isinf(result) or abs(result) > MAX_SAFE_RESULT:
        raise ValueError("addition overflows")
    return result


def mod(left: float, right: float) -> float:
    """Return math.fmod of the operands (sign follows the dividend).

    Raises:
        ValueError: when the divisor is zero.
    """
    if right == ZERO:
        raise ValueError("modulo by zero")
    result = math.fmod(left, right)
    if math.isnan(result):
        raise ValueError("modulo produced NaN")
    return result


def power(base: float, exponent: float) -> float:
    """Return math.pow of the operands.

    Raises:
        ValueError: on domain errors (negative base with fractional
            exponent) and on overflow beyond the safe range.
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
    """Dispatch to the binary function registered for the operator.

    Raises:
        KeyError: when the operator name is not registered.
    """
    function = OPERATIONS[operator]
    return function(left, right)
